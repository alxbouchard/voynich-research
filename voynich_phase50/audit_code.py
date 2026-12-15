"""Read-only static audit of the pinned TACL branch; no upstream imports.

Checks are conditional on explicitly resolved source configurations. They do
not assert that a later CPU port or command actually used those settings.
Only audit_code.json is written. No training or unpickling occurs here.
"""
import ast
import copy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
UPSTREAM = ROOT / 'upstream'
XIB = UPSTREAM / 'xib'
PIN = '50dd1d4133ad154d89f37c476ad7a4adff06e970'


def require(value, label):
    if not value:
        raise AssertionError(label)


def dotted(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return dotted(node.value) + '.' + node.attr
    return ''


def literal(node):
    try:
        return ast.literal_eval(node)
    except (ValueError, TypeError):
        return {'unresolved_expression': ast.dump(node, include_attributes=False)}


def get_method(tree, class_name, name):
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == class_name)
    return next(n for n in cls.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name)


def names_loaded(node):
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}


def expression(node, settings):
    """Resolve only constants and simple g.setting branches; unknown stays None."""
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == 'g':
        return settings.get(node.attr)
    if isinstance(node, ast.BoolOp):
        values = [expression(n, settings) for n in node.values]
        if isinstance(node.op, ast.Or):
            if any(v is True for v in values):
                return True
            if all(v is False for v in values):
                return False
        if isinstance(node.op, ast.And):
            if any(v is False for v in values):
                return False
            if all(v is True for v in values):
                return True
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        value = expression(node.operand, settings)
        return None if value is None else not value
    if isinstance(node, ast.Compare) and len(node.ops) == len(node.comparators) == 1:
        left, right = expression(node.left, settings), expression(node.comparators[0], settings)
        if left is not None and right is not None:
            if isinstance(node.ops[0], ast.Eq):
                return left == right
            if isinstance(node.ops[0], ast.NotEq):
                return left != right
    return None


class PruneKnownBranches(ast.NodeTransformer):
    def __init__(self, settings):
        self.settings = settings

    def visit_If(self, node):
        value = expression(node.test, self.settings)
        if value is True or value is False:
            chosen = node.body if value else node.orelse
            out = []
            for statement in chosen:
                changed = self.visit(statement)
                out.extend(changed if isinstance(changed, list) else [changed])
            return [x for x in out if x is not None]
        return self.generic_visit(node)


def pruned(node, settings):
    return PruneKnownBranches(settings).visit(copy.deepcopy(node))


def attrs(node):
    return sorted({dotted(n) for n in ast.walk(node) if isinstance(n, ast.Attribute)})


def main():
    manifest = json.loads((ROOT / 'source_manifest.json').read_text())
    require(len(manifest) == 103, '103 archived source blobs')
    pins = {}
    for entry in manifest:
        path = UPSTREAM / entry['dest'] / entry['path']
        raw = path.read_bytes()
        blob_hash = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
        require(blob_hash == entry['sha'] == entry['returned_sha'], 'Git identity: ' + str(path))
        require(len(raw) == entry['size'], 'byte count: ' + str(path))
        pins.setdefault(entry['repo'], set()).add(entry['pin'])
    require(pins['j-luo93/xib'] == {PIN}, 'TACL commit identity')

    sources, trees = {}, {}
    for path in sorted(UPSTREAM.rglob('*.py')):
        relative = str(path.relative_to(UPSTREAM))
        sources[relative] = path.read_text()
        trees[relative] = ast.parse(sources[relative], filename=relative)
    cfg_tree = trees['xib/xib/cfg.py']
    classes = {n.name: n for n in cfg_tree.body if isinstance(n, ast.ClassDef)}
    defaults = {}
    for filename, tree in trees.items():
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and dotted(n.func).endswith('add_argument') and n.args:
                name = literal(n.args[0])
                if not isinstance(name, str):
                    continue
                kw = {k.arg: k.value for k in n.keywords}
                if 'default' in kw:
                    defaults.setdefault(name, []).append({'value': literal(kw['default']),
                                                         'file': filename, 'line': n.lineno})

    def resolve_class(name):
        node = classes[name]
        resolved, ancestry = {}, []
        for base in node.bases:
            if isinstance(base, ast.Name) and base.id in classes:
                parent, chain = resolve_class(base.id)
                resolved.update(parent)
                ancestry.extend(chain)
        ancestry.append(name)
        for n in node.body:
            if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and n.value is not None:
                resolved[n.target.id] = literal(n.value)
            if isinstance(n, ast.Assign):
                for target in n.targets:
                    if isinstance(target, ast.Name):
                        resolved[target.id] = literal(n.value)
            if isinstance(n, ast.FunctionDef) and n.name == '__post_init__':
                # These two audited chains only use super then literal self paths.
                for child in n.body:
                    if isinstance(child, ast.AnnAssign) and dotted(child.target).startswith('self.'):
                        resolved[child.target.attr] = literal(child.value)
                    elif isinstance(child, ast.Assign):
                        for target in child.targets:
                            if dotted(target).startswith('self.'):
                                resolved[target.attr] = literal(child.value)
        return resolved, ancestry

    relevant_defaults = ['use_oracle', 'use_full_oracle', 'use_vc_oracle', 'segmented',
                         'evaluate_only', 'span_candidates', 'input_format', 'num_anneal_steps',
                         'top_k_predictions', 'max_word_length']
    base_defaults = {}
    for name in relevant_defaults:
        entries = defaults[name]
        require(all(e['value'] == entries[0]['value'] for e in entries), 'unambiguous default: ' + name)
        base_defaults[name] = entries[0]['value']
    profiles = {}
    missing_inputs = []
    for name in ['FinalNon', 'FinalGothicNon100', 'FinalUgaReal']:
        inherited, ancestry = resolve_class(name)
        settings = dict(base_defaults)
        settings.update(inherited)
        settings['saved_model_path'] = None  # Explicit no-checkpoint condition, not inferred runtime state.
        for flag in ['use_oracle', 'use_full_oracle', 'use_vc_oracle']:
            require(settings[flag] is False, name + ': no phonetic/frequency oracle by default')
        for field in ['data_path', 'vocab_path']:
            value = settings[field]
            require(isinstance(value, str), 'literal configured source path')
            missing_inputs.append({'profile': name, 'field': field, 'path': value,
                                   'exists_in_upstream': (XIB / value).exists()})
        profiles[name] = {'settings': settings, 'inheritance_chain': ancestry}
    base = profiles['FinalNon']['settings']
    require(base['input_format'] == 'text' and base['span_candidates'] == 'all'
            and base['use_new_model'] is True and base['segmented'] is False,
            'Gothic base route is text with unprovided word boundaries')
    uga = profiles['FinalUgaReal']['settings']
    require(uga['lost_lang'] == 'got' and uga['span_candidates'] == 'oracle_word', 'document Ugaritic inherited caveats')

    trainer = trees['xib/xib/training/trainer.py']
    model = trees['xib/xib/model/extract_model.py']
    manager = trees['xib/xib/training/manager.py']
    loader = trees['xib/xib/aligned_corpus/data_loader.py']
    proposer = trees['xib/xib/model/span_proposer.py']
    analyzer = trees['xib/xib/training/analyzer.py']
    train_step = get_method(trainer, 'ExtractTrainer', 'train_one_step')
    active_train = pruned(train_step, base)
    require('self.model.align_units' not in attrs(active_train), 'phonetic-oracle loss removed by disabled flags')
    forbidden_fields = {'gold', 'known_tokens', 'known_lemmas', 'known_stems', 'lost_stems', 'gold_tag_seq'}
    def forbidden_uses(node):
        return [{'field': n.attr, 'line': n.lineno} for n in ast.walk(node)
                if isinstance(n, ast.Attribute) and n.attr in forbidden_fields]
    require(not forbidden_uses(active_train), 'no direct cognate truth consumption in loss step')
    require(not forbidden_uses(get_method(analyzer, 'ExtractAnalyzer', 'analyze')),
            'no direct cognate truth consumption in analyzer')
    require(not forbidden_uses(pruned(model, base)), 'no direct cognate truth consumption in model')
    require(any(isinstance(n, ast.Call) and dotted(n.func).endswith('.backward') for n in ast.walk(active_train)),
            'actual gradient-update method located')
    require(not any(isinstance(n, ast.Call) and 'evaluat' in dotted(n.func) for n in ast.walk(active_train)),
            'loss step does not invoke evaluation')

    all_span = get_method(proposer, 'AllSpanProposer', '_propose_candidates')
    require('sentences' not in names_loaded(all_span), 'all-spans proposer ignores annotated sentence objects')
    batch_init = get_method(loader, 'AlignedTextBatch', '__post_init__')
    batch_calls = [n for n in ast.walk(batch_init)
                   if isinstance(n, ast.Call) and dotted(n.func).endswith('.to_unsegmented')]
    require(len(batch_calls) == 1, 'single text sequence construction')
    kwargs = {k.arg: literal(k.value) for k in batch_calls[0].keywords}
    require(kwargs['annotated'] is False and kwargs['is_lost_ipa'] is False,
            'text batch does not obtain lost IPA values or annotated cognates')
    active_model = pruned(model, base)
    require('self.vocab.vocab_counts' not in attrs(active_model), 'known-side target frequencies not injected')
    sentence_references = []
    for n in ast.walk(active_model):
        if isinstance(n, ast.Attribute) and dotted(n) == 'batch.sentences':
            sentence_references.append(n.lineno)
    require(sentence_references == [206], 'annotated sentences reach model only through span proposer')

    init = get_method(manager, 'ExtractManager', '__init__')
    # Oracle table construction must be under its documented conditional guard.
    oracle_guards = [n for n in ast.walk(init) if isinstance(n, ast.If)
                     and {'g.use_oracle', 'g.use_full_oracle'} <= set(attrs(n.test))]
    require(len(oracle_guards) == 1 and expression(oracle_guards[0].test, base) is False,
            'both phonetic tables disabled under base configuration')
    active_init = pruned(init, base)
    require(not any(isinstance(n, ast.Call) and dotted(n.func) == 'align' for n in ast.walk(active_init)),
            'no oracle table alignment call in base initialization')
    registrations = [n for n in ast.walk(init) if isinstance(n, ast.Call)
                     and dotted(n.func).endswith('.register_data_loader')]
    require(len(registrations) == 2 and all(dotted(n.args[1]) == 'g.data_path' for n in registrations),
            'training and evaluation deliberately use same corpus path')
    save = get_method(trainer, 'ExtractTrainer', 'save')
    require(not any(isinstance(n, ast.Call) and dotted(n.func).endswith('.update') for n in ast.walk(save)),
            'no metric-based best-checkpoint selection in tacl trainer.save')

    top_k_hits = []
    for filename, text in sources.items():
        if not filename.startswith('xib/xib/'):
            continue
        for i, line in enumerate(text.splitlines(), 1):
            if 'top_k_predictions' in line or '.topk(' in line or 'A@10' in line:
                top_k_hits.append({'file': filename, 'line': i, 'text': line.strip()})
    require(len(top_k_hits) == 1 and top_k_hits[0]['line'] == 96,
            'top-k is declared but no aggregation implementation found')
    evaluator = trees['xib/xib/training/evaluator.py']
    eval_method = get_method(evaluator, 'AlignedExtractEvaluator', 'evaluate')
    require(any(isinstance(n, ast.Call) and dotted(n.func) == '_get_prf_metrics' for n in ast.walk(eval_method)),
            'native result is precision/recall/F1, not A@10')
    training_constants = {k: base[k] for k in ['input_format', 'known_lang', 'lost_lang', 'use_stem',
                           'use_new_model', 'optim_cls', 'learning_rate', 'dim', 'dropout', 'num_steps',
                           'num_anneal_steps', 'init_ins_del_cost', 'min_ins_del_cost',
                           'span_candidates', 'use_oracle', 'use_full_oracle', 'use_vc_oracle']}
    evidence = {
        'trainer_loss': {'file': 'xib/xib/training/trainer.py', 'line': train_step.lineno},
        'all_span_proposer_ignores_sentences': {'file': 'xib/xib/model/span_proposer.py', 'line': all_span.lineno},
        'text_batch_unannotated': {'file': 'xib/xib/aligned_corpus/data_loader.py', 'line': batch_calls[0].lineno},
        'oracle_guard': {'file': 'xib/xib/training/manager.py', 'line': oracle_guards[0].lineno},
        'same_corpus_paths': [{'file': 'xib/xib/training/manager.py', 'line': n.lineno} for n in registrations],
        'native_metrics': {'file': 'xib/xib/training/evaluator.py', 'line': eval_method.lineno},
        'latest_checkpoint': {'file': 'xib/xib/training/trainer.py', 'line': save.lineno}}
    report = {
        'status': 'STATIC_CHECKS_PASS_WITH_LIMITS', 'upstream_blobs_verified': len(manifest),
        'upstream_python_files_parsed': len(trees),
        'pins': {repo: sorted(values) for repo, values in sorted(pins.items())},
        'method': 'stdlib AST parsing and source inspection; no upstream imports, training or checkpoint loading',
        'FinalNon_training_constants': training_constants,
        'profiles': profiles, 'configured_input_paths': missing_inputs,
        'top_k_occurrences': top_k_hits, 'evidence': evidence,
        'findings': [
            'For the resolved FinalNon text/all-spans/no-oracle/no-checkpoint configuration, no direct semantic or phonetic truth use is found in the active training loss route inspected.',
            'Lost phonetic features and cognate annotations are present in loaded corpus objects, not physically air-gapped; text collation discards lost IPA features and constructs unannotated character IDs.',
            'The model receives annotated sentence objects only via the all-spans proposer; that proposer does not read its sentences argument.',
            'Known vocabulary, known IPA features and cognate-enriched vocabulary selection are supplied information, not inferred by the model.',
            'Train and evaluation use the same corpus, with different training flags; this is not a held-out accuracy test.',
            'FinalUgaReal inherits lost_lang=got and explicitly requests oracle_word spans. These settings require explicit review and disclosure for any reconstructed Ugaritic experiment.',
            'Native evaluator computes span/content P/R/F. The top_k_predictions declaration has no consumer found in the archived xib Python sources.',
            'All target corpus/lexicon paths listed here must be supplied separately; the audit records availability without substituting data.',
            'No new phonetic key recovery is established by loading an existing checkpoint or by running an embedding demo.'
        ],
        'required_runtime_readback': [
            'Archive fully resolved settings after all CLI/checkpoint overrides.',
            'Verify use_oracle=false, use_full_oracle=false, use_vc_oracle=false and input_format=text.',
            'For from-scratch recovery verify no saved_model_path and archive initial unknown alignment weights.',
            'Disclose word-boundary/oracle_word input separately from hidden phonetic values.',
            'Verify the CPU port does not alter loss, candidate constraints or dataflow.',
            'Recommended stronger dynamic control: alter only gold alignments and lost IPA values while preserving surface text, known vocabulary, ordering and seed; compare model inputs, loss and first gradient update.',
            'Any learned checkpoint must be checked for missing/unexpected parameter keys because upstream loading uses strict=False.'
        ],
        'limitations': [
            'Static analysis is not a formal whole-program noninterference proof.',
            'Actual CPU execution, argument overrides, imported dependencies and generated datasets are not audited by this script.',
            'Source annotations can still influence preprocessing, vocabulary design, exclusions and later selection even when absent from the optimizer loss.',
            'Missing original data and native A@10 aggregation preclude claiming exact published-result reproduction from these checks alone.'
        ]}
    (ROOT / 'audit_code.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'status': report['status'], 'blobs': len(manifest), 'python_files': len(trees),
                      'missing_input_paths': sum(not row['exists_in_upstream'] for row in missing_inputs),
                      'top_k_occurrences': len(top_k_hits)}, sort_keys=True))


if __name__ == '__main__':
    main()
