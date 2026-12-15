"""Run one frozen seed, including initial/final inference, with bounded jobs."""
import argparse, datetime, hashlib, json, os, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument('seed', type=int, choices=list(range(51001,51006)))
ap.add_argument('--python', default='/private/tmp/voynich-phase50-luo/venv/bin/python')
args = ap.parse_args()
protocol = json.loads((ROOT/'PROTOCOL.json').read_text())
freeze = json.loads((ROOT/'FREEZE.json').read_text())
for relative, expected in freeze['files'].items():
    assert hashlib.sha256((ROOT/relative).read_bytes()).hexdigest() == expected, relative
out = ROOT/'runs'/str(args.seed)
out.mkdir(parents=True,exist_ok=False)

def write(path,value):
    Path(path).write_text(json.dumps(value,indent=2)+'\n')

base = ['--cfg','FinalNon','--data_path',str(ROOT/'data/train.tsv'),
        '--vocab_path',str(ROOT/'data/vocab.words'),'--lost_lang','unk','--known_lang','non',
        '--input_format','text','--no_use_stem','--span_candidates','all',
        '--no_use_oracle','--no_use_full_oracle','--no_use_vc_oracle','--no_save_model_ret',
        '--no_downsample','--no_segmented','--no_freq_hack','--random_seed',str(args.seed),
        '--no_save_alignment','--num_steps','3000','--num_rounds','1','--char_per_batch','80',
        '--min_word_length','1','--min_segment_length','1',
        '--max_word_length',str(protocol['max_word_length']),
        '--max_segment_length',str(protocol['max_segment_length']),
        '--check_interval','100','--eval_interval','3000','--save_interval','3000']
env = dict(os.environ, PYTHONHASHSEED=str(args.seed), CUDA_VISIBLE_DEVICES='', PYTHONDONTWRITEBYTECODE='1')
summary = {'seed':args.seed,'status':'running','jobs':[],
           'protocol_sha256':hashlib.sha256((ROOT/'PROTOCOL.json').read_bytes()).hexdigest(),
           'freeze_sha256':hashlib.sha256((ROOT/'FREEZE.json').read_bytes()).hexdigest()}
write(out/'RUN.json',summary)
for mode in ('train','initial','final'):
    folder=out/mode
    folder.mkdir()
    command=[args.python,str(ROOT/'worker.py'),mode,*base,'--log_dir',str(folder/'native')]
    timeout=3600 if mode=='train' else 300
    record={'mode':mode,'command':command,'timeout_seconds':timeout,'status':'running',
            'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
    started=time.monotonic()
    with (folder/'stdout.txt').open('w') as stdout,(folder/'stderr.txt').open('w') as stderr:
        proc=subprocess.Popen(command,cwd=ROOT,env=env,stdout=stdout,stderr=stderr)
        record['pid']=proc.pid
        write(folder/'JOB.json',record)
        try:
            code=proc.wait(timeout=timeout)
            record.update(returncode=code,status='complete' if code==0 else 'failed')
        except subprocess.TimeoutExpired:
            proc.kill();proc.wait()
            record.update(returncode=proc.returncode,status='timeout')
    record['elapsed_seconds']=time.monotonic()-started
    write(folder/'JOB.json',record)
    summary['jobs'].append(record)
    write(out/'RUN.json',summary)
    print(json.dumps({'seed':args.seed,'mode':mode,'status':record['status'],
                     'elapsed_seconds':record['elapsed_seconds']}),flush=True)
    if record['status']!='complete':
        summary['status']=record['status'];write(out/'RUN.json',summary)
        sys.exit(1)
summary['status']='complete'
write(out/'RUN.json',summary)
