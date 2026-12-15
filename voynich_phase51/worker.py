"""Execute the pinned original model; inference keeps the training alphabet.

This process never opens GOLD.json or the IE-CoR cognate/meaning tables.
Its TSV annotations are constant placeholders. The optimizer is upstream.
"""
import hashlib, json, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODE = sys.argv.pop(1)
assert MODE in ('train', 'initial', 'final')
os.environ['CUDA_VISIBLE_DEVICES'] = ''
sys.path[:0] = [str(ROOT/'runtime/xib'), str(ROOT/'runtime/dev_misc')]
import torch
torch.set_num_threads(2)
torch.set_num_interop_threads(2)
from dev_misc.arglib import g, parse_args, show_args
from dev_misc.devlib import initiate
from dev_misc.devlib.named_tensor import patch_named_tensors, register_tensor_cls
from dev_misc.trainlib import set_random_seeds
from xib.cfg import reg
from xib.model.log_tensor import LogTensor
from xib.training.manager import ExtractManager
from xib.training.task import ExtractTask
from xib.aligned_corpus.corpus import AlignedCorpus
from xib.aligned_corpus.dataset import AlignedDataset
from xib.aligned_corpus.data_loader import AlignedDataLoader, AlignedTextBatch, BaseAlignedBatch
from xib.training.evaluator import AlignedExtractEvaluator

def clean(v):
    if isinstance(v, Path): return str(v)
    if isinstance(v, dict): return {str(k):clean(x) for k,x in v.items()}
    if isinstance(v, (list,tuple)): return [clean(x) for x in v]
    if isinstance(v, (str,int,float,bool)) or v is None: return v
    raise TypeError(type(v))

def dump(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)+'\n')

initiate(reg, logger=True, log_dir=True, log_level=True, gpus=True, random_seed=True, commit_id=False)
patch_named_tensors()
register_tensor_cls(LogTensor)
parse_args()
show_args()
set_random_seeds(g.random_seed)
assert g.input_format == 'text' and g.span_candidates == 'all'
assert not (g.use_oracle or g.use_full_oracle or g.use_vc_oracle or g.use_stem or g.segmented)
assert g.saved_model_path is None and not g.evaluate_only
assert g.num_steps == 3000 and g.num_rounds == 1
manager = ExtractManager()
model = manager.model
fit_charset = AlignedTextBatch.lost_char_set
fit_units = list(map(str, fit_charset.id2unit))
vocab_units = list(map(str, model.vocab.char_set.id2unit))
vocab_words = list(map(str, model.vocab.vocab))
assert len(fit_units) == 25  # 24 observed Gothic signs plus upstream DELETE.
assert all('𐌀' <= c <= '𐍋' or c == '<DELETE>' for c in fit_units)
dump(g.log_dir/'MODEL_INPUTS.json', {
    'mode': MODE, 'settings': clean(g.as_dict()), 'lost_units': fit_units,
    'known_units': vocab_units, 'known_words': vocab_words,
    'truth_annotations_opened': False, 'provided_lost_phonetic_values': False,
    'training_tsv_sha256': hashlib.sha256(Path(g.data_path).read_bytes()).hexdigest(),
    'known_lexicon_sha256': hashlib.sha256(Path(g.vocab_path).read_bytes()).hexdigest()
})

if MODE == 'train':
    manager.run()
    assert manager.trainer.tracker['total_step'].value == 3000
    dump(g.log_dir/'TRAINING_COMPLETE.json', {'seed':g.random_seed,'steps':3000,
        'model_state_tensors':len(model.state_dict()),'status':'complete'})
else:
    name = 'saved.init' if MODE == 'initial' else 'saved.0_3000.latest'
    checkpoint = ROOT/'runs'/str(g.random_seed)/'train'/'native'/name
    # Only load the local checkpoint produced by this phase's own training.
    saved = torch.load(checkpoint, map_location='cpu', weights_only=False)
    model.load_state_dict(saved['model'], strict=True)
    manager.trainer.ins_del_cost = 3.5
    manager.trainer.temperature = 0.2
    manager.trainer.context_weight = 0.0
    manager.trainer.global_baseline = 1e-8
    manager.trainer.bij_reg = 0.0
    manager.trainer.ent_reg = 0.0
    manager.trainer.er = 0.5
    model.eval()
    with torch.no_grad():
        alignment = model.get_alignment(reverse=False).rename(None)
    dump(g.log_dir.parent/'ALIGNMENT.json', {'seed':g.random_seed,'stage':MODE,
         'direction':'known unit to lost sign; upstream get_alignment(reverse=False)',
         'known_units':vocab_units,'lost_units':fit_units,'values':alignment.tolist(),
         'vowel_weight':g.vowel_weight,'normalization_note':'upstream adds 1e-8 after weighted exponential'})
    for partition in ('train','test'):
        # Direct construction avoids DataLoaderRegistry's use of global data_path.
        data_path = ROOT/'data'/f'{partition}.tsv'
        corpus = AlignedCorpus.from_tsv('unk','non',str(data_path))
        assert corpus.char_sets['unk'] is fit_charset
        assert list(map(str,corpus.char_sets['unk'].id2unit)) == fit_units
        dataset = AlignedDataset(corpus)
        assert len(dataset) == len(corpus), 'No silent length filtering permitted'
        dl = AlignedDataLoader(dataset, ExtractTask(training=False))
        assert AlignedTextBatch.lost_char_set is fit_charset
        assert list(map(str,BaseAlignedBatch.known_vocab.vocab)) == vocab_words
        assert list(map(str,BaseAlignedBatch.known_vocab.char_set.id2unit)) == vocab_units
        evaluator = AlignedExtractEvaluator(model, dl, model.vocab)
        with torch.no_grad():
            _, annotations = evaluator._evaluate_core('frozen_'+MODE+'_'+partition)
        # Sequence IDs are opaque row numbers; no source FormID or concept is read.
        source_to_id = {''.join(w.lost_token.form for w in sentence.words): f'{partition}_{i:03d}'
                        for i,sentence in enumerate(corpus.sentences)}
        assert len(source_to_id) == len(corpus.sentences)
        rows=[]
        for annotation in annotations:
            source=''.join(w.lost_token.form for w in annotation.sentence.words)
            predictions=[]
            for match in annotation.top_matched:
                for seg in match.hypothesis.segments:
                    for ss in seg.single_segments:
                        for ipa in sorted(map(str,seg.aligned_contents)):
                            predictions.append({'start':ss.start,'end':ss.end,'ipa':ipa,
                                'raw_avg_char_log_prob':float(match.raw_avg_char_log_prob)})
            rows.append({'sequence_id':source_to_id[source],'source':source,'predictions':predictions})
        assert len(rows)==len(corpus.sentences)
        rows.sort(key=lambda x:x['sequence_id'])
        dump(g.log_dir.parent/f'PREDICTIONS_{partition}.json',{
            'seed':g.random_seed,'stage':MODE,'partition':partition,'sequences':rows,
            'checkpoint_sha256':hashlib.sha256(checkpoint.read_bytes()).hexdigest(),
            'inference_parameters':{'ins_del_cost':3.5,'temperature':0.2,'global_baseline':1e-8},
            'lost_units':fit_units,'known_units':vocab_units,'known_vocabulary':vocab_words})
    dump(g.log_dir/'INFERENCE_COMPLETE.json',{'seed':g.random_seed,'stage':MODE,'status':'complete'})
