"""Bounded, recorded subprocess for the pinned original model entry point."""
import argparse, hashlib, json, os, subprocess, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument('variant', choices=['base', 'rotated_labels', 'changed_unused_ipa'])
ap.add_argument('--attempt', type=int, default=1)
a = ap.parse_args()
label = f'{a.variant}_{a.attempt}'
out = ROOT / 'smoke_runs' / label
out.mkdir(parents=True, exist_ok=False)
args = [str(ROOT/'venv/bin/python'), str(ROOT/'run_original.py'),
        '--cfg', 'FinalUgaReal', '--data_path', str(ROOT/'smoke_data'/f'{a.variant}.tsv'),
        '--vocab_path', str(ROOT/'smoke_data/vocab.words'), '--lost_lang', 'unk', '--known_lang', 'kno',
        '--input_format', 'text', '--no_use_stem', '--span_candidates', 'all',
        '--no_use_oracle', '--no_use_full_oracle', '--no_use_vc_oracle', '--no_save_model_ret',
        '--no_downsample', '--no_segmented', '--no_freq_hack', '--random_seed', '50001',
        '--no_save_alignment', '--num_steps', '5', '--num_rounds', '1', '--char_per_batch', '200',
        '--max_word_length', '7', '--max_segment_length', '20', '--min_word_length', '3',
        '--check_interval', '5', '--eval_interval', '5', '--save_interval', '5',
        '--log_dir', str(out/'native')]
record = {'variant': a.variant, 'attempt': a.attempt, 'command': args, 'timeout_seconds': 120,
          'protocol_sha256': hashlib.sha256((ROOT/'SMOKE_PROTOCOL.json').read_bytes()).hexdigest(),
          'compatibility_sha256': hashlib.sha256((ROOT/'COMPATIBILITY.json').read_bytes()).hexdigest()}
start = time.monotonic()
with (out/'stdout.txt').open('w') as stdout, (out/'stderr.txt').open('w') as stderr:
    try:
        env = dict(os.environ, PYTHONHASHSEED='50001', CUDA_VISIBLE_DEVICES='')
        result = subprocess.run(args, cwd=ROOT, env=env, stdout=stdout, stderr=stderr, timeout=120)
        record['returncode'] = result.returncode
    except subprocess.TimeoutExpired:
        record['timed_out'] = True
record['elapsed_seconds'] = time.monotonic() - start
(out/'RUN.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps(record))
