"""Assess the orientation score before running any test on the target."""
import argparse
from pathlib import Path
from corpus import EDITIONS, RESULT, check_inputs, save_json, save_csv
from direction159 import controls

VARIANTS = [(e, s) for e in EDITIONS for s in (False, True)]


def name(e, split):
    return e + ('_split' if split else '_joined')


def gate159(output=None, verbose=False):
    check_inputs()
    out, blocks, trials = {}, [], []
    for e, split in VARIANTS:
        info, b, t = controls(e, split)
        key = name(e, split)
        out[key] = info
        blocks.extend(b)
        trials.extend(t)
        if verbose:
            print(key, {k: v for k, v in info.items() if k != 'inputs'}, flush=True)
    out['proceed'] = all(info['pass_control'] for info in out.values())
    if output:
        save_json(output / 'control159.json', out)
        save_csv(output / 'blocks159.csv', blocks)
        save_csv(output / 'shuffles159.csv', trials)
    return out


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--out', type=Path, default=RESULT)
    print('159 proceed:', gate159(p.parse_args().out, True)['proceed'])
