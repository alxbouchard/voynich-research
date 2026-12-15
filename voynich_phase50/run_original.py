"""Run the original tacl entry point on CPU, with explicit source paths."""
import os, runpy, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
os.environ['CUDA_VISIBLE_DEVICES'] = ''
sys.path[:0] = [str(ROOT / 'runtime' / 'xib'), str(ROOT / 'runtime' / 'dev_misc')]
import torch
torch.set_num_threads(2)
torch.set_num_interop_threads(2)
runpy.run_module('xib.main', run_name='__main__')
