"""Replay the released R14 computations and compare outputs without editing them."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import re

from inventory import HERE, readcsv, registry, require, sha

RES = HERE/'results'
CTL = HERE/'controls'


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def manifest_check(root):
    manifest = root/'MANIFEST.sha256'
    require(not manifest.is_symlink() and manifest.is_file(), 'missing manifest')
    seen = set()
    for line in manifest.read_text(encoding='ascii').splitlines():
        match = re.fullmatch(r'([0-9a-f]{64})  ([A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*)',line)
        require(match is not None,'invalid manifest format')
        digest, name = match.groups()
        p = root
        for item in name.split('/'):
            require(item not in ('.','..'), 'unsafe component')
            p = p/item
            require(not p.is_symlink(),'symlink')
        require(name not in seen and p.is_file() and sha(p.read_bytes()) == digest,'check '+name)
        seen.add(name)
    require({'decision.json','reader.py','measure.py','results/reserve.csv','results/printed.csv',
             'controls/sources.csv','audit.py','README.md','replay.py'} <= seen, 'missing core files')
    print(len(seen), 'file digests match')


def check_tables():
    d = load(HERE/'decision.json')
    require(d['decision']=='stop_before_manuscript' and d['manuscript_text_scored'] is False and
            d['manuscript_score'] is None and d['external_confirmation'] is False and
            d['independent_target_registry_available'] is False and not d['translation_claim'], 'decision')
    sources = registry()
    cov = readcsv(CTL/'coverage.csv')
    require(len(sources)==d['registered_publications'] and len({r['group'] for r in sources})==61
            and sum(int(r['bytes']) for r in sources)==26124910,'books')
    require([r['id'] for r in sources]==[r['book'] for r in cov] and
            sum(int(r['blocks']) for r in cov)==98322 and sum(int(r['union'])>0 for r in cov)==43,
            'coverage')
    screen = readcsv(CTL/'screening.csv')
    require(Counter(r['book'] for r in screen) == Counter({r['book']:int(r['union']) for r in cov
            if int(r['union'])}) and len(screen)==295, 'screened counts')
    anchors = readcsv(CTL/'anchors.csv')
    joins = readcsv(CTL/'joins.csv')
    times = readcsv(CTL/'times.csv')
    cross = readcsv(CTL/'cross.csv')
    require([r['case'] for r in screen if r['decision']=='retain']==[r['case'] for r in anchors],
            'anchor mismatch')
    require(len(times)==192 and sum(r['candidate']=='1' for r in times)==70 and
            [r['line'] for r in times if r['result']=='exploratory']==[r['line'] for r in cross],
            'historical cross-references')
    key = {('natural',r['book'],r['case']): r for r in anchors}
    key.update({(r['kind'],r['book'],r['pair']):r for r in joins})
    key.update({('cross','69425',r['line']):r for r in cross})
    scored = readcsv(RES/'printed.csv')
    require(len(scored)==len(key)==157 and len({r['book'] for r in scored})==
            d['printed_contributing_publications'],'printed groups')
    rows = {(r['tier'],r['book'],r['case']):r for r in scored}
    require(set(rows)==set(key),'printed identifiers')
    outcomes = {}
    for name, r in rows.items():
        m = [int(key[name][s]) for s in ['month0','month1']]
        require(1 <= min(m) < max(m) <= 12,'months')
        require(int(r['truth']) == (int(m[0]>m[1]) ^ int(r['subject_flip']) ^ int(r['option_flip'])),
                'target '+r['case'])
        if r['full']!=r['truth'] or r['full']!=r['rank'] or (
                r['tier']=='natural' and r['proximity']!=r['full']):
            def label(w):
                return 'abstain' if r[w]=='NA' else ('correct' if r[w]==r['truth'] else 'wrong')
            outcomes[name] = [r['line'], *map(str,m), *map(label,['full','rank','proximity'])]
    notes = readcsv(RES/'discordances.csv')
    require(len(notes)==len(outcomes)==10,'discordance count')
    for r in notes:
        require(outcomes.pop((r['tier'],r['book'],r['case'])) ==
                [r[k] for k in ('line','month0','month1','reader_status','rank_status','proximity_status')],
                'error inventory '+r['case'])
    natural = [r for r in scored if r['tier']=='natural']
    groups = Counter(r['book'] for r in natural)
    def correct(records, method):
        return sum(r[method]==r['truth'] for r in records)
    require(dict(cases=len(natural), publications=len(groups),reader=correct(natural,'full'),
            rank=correct(natural,'rank'),proximity=correct(natural,'proximity'),
            proximity_abstained=sum(r['proximity']=='NA' for r in natural),
            different_from_rank=sum(r['rank']!=r['full'] for r in natural),
            largest_group=max(groups.values()))==d['printed_natural'],'natural counts')
    require(max(groups.values()) < d['minimum_cases_per_group'] and
            len(groups) < d['independent_groups_needed'] and d['qualifying_groups']==0,'power')
    joined = [r for r in scored if r['tier'] in {'field','joined'}]
    extra = [r for r in scored if r['tier']=='cross']
    require(dict(cases=len(joined),reader=correct(joined,'full'),rank=correct(joined,'rank'))==
            d['joined'] and all(r['full']==r['rank']==r['proximity'] for r in joined),'joined')
    c = d['exploratory_parkinson']
    require((len(extra),correct(extra,'full'),correct(extra,'rank'))==(c['cases'],c['reader'],c['rank'])
            and [int(r['line']) for r in extra if r['full']!=r['rank']]==[c['only_gain_line']]
            and c['novel_confirmatory_gains']==0,'discovery case')
    sums = readcsv(RES/'printed_summary.csv')
    expected_groups = {(r['tier'],v) for r in scored for v in ('all',r['book'])}
    require(len(sums)==len(expected_groups),'printed summary groups')
    for s in sums:
        expected_groups.remove((s['tier'],s['book']))
        subset = [r for r in scored if r['tier']==s['tier'] and s['book'] in ('all',r['book'])]
        require(len(subset)==int(s['cases']),'printed sample size')
        for method in ('full','bag','bigram','rank','proximity','layout','scramble'):
            require(correct(subset,method)==int(s[method]) and
                    sum(r[method]=='NA' for r in subset)==int(s['na_'+method]),'printed summary')
    stylized = readcsv(RES/'standardized.csv')
    for condition, primary, joint in [('reference',157,157),('unfamiliar',71,0)]:
        subset = [r for r in stylized if r['family']==condition]
        require(len(subset)==157 and sum(int(r['correct']) for r in subset)==primary and
                sum(int(r['all_four']) for r in subset)==joint,'reformulation')
    sim = {r['family']:r for r in readcsv(RES/'reserve_summary.csv')}
    require(len(sim)==d['reserve_families'] and all(int(s['books'])==d['reserve_lots_per_family']
            and int(s['cases'])==d['reserve_cases_per_family'] for s in sim.values()),'reserve')
    for field, count in [('required_R','R'), ('required_G','G'), ('negative_primary_alerts','P')]:
        for family, k in d[field].items():
            require(int(sim[family][count])==k and sim[family][count+'_gate']=='pass',family)
    for fam,k in [('reference','registered_reference_correct'), ('twin','independent_registry_same_text_correct'),
                  ('unfamiliar','unfamiliar_positive_correct')]:
        require(int(sim[fam]['full'])==d[k],'summary '+fam)
    require(int(sim['unfamiliar']['R'])==d['unfamiliar_positive_R'],'stress')
    print('Source inventory, decisions, printed summaries and error table match')


def main():
    parser = ArgumentParser()
    parser.add_argument('--tables-only',action='store_true',help='skip the simulation')
    parser.add_argument('--source',type=Path,help='local folder of 64 text files')
    parser.add_argument('--workers',type=int,choices=range(1,10),default=1)
    parser.add_argument('--audit',action='store_true',help='also run the alternative scoring implementation')
    opt = parser.parse_args()
    if opt.tables_only and (opt.audit or opt.source):
        parser.error('use --tables-only by itself')
    manifest_check(HERE)
    check_tables()
    from sparse_cases import replay as replay_positions
    with TemporaryDirectory(prefix='R14-positions-') as tmp:
        replay_positions(Path(tmp),opt.source)
    if opt.tables_only:
        return
    from measure import run
    with TemporaryDirectory(prefix='R14-replay-') as tmp:
        folder = Path(tmp)
        filenames = []
        for stage in ('development','reserve'):
            run(stage,folder,opt.workers)
            filenames.extend([stage+'.csv',stage+'_summary.csv'])
        import variety
        from inventory import writecsv
        writecsv(folder/'variety.csv', variety.count())
        filenames.append('variety.csv')
        if opt.source:
            import check_inputs, printed
            require(check_inputs.run(opt.source)==load(CTL/'input_checks.json'),'book checks')
            printed.run(opt.source,folder)
            filenames.extend(['printed.csv','printed_summary.csv','standardized.csv'])
        else:
            print('No local editions supplied. Source-text reconstruction skipped.')
        for f in filenames:
            require((RES/f).read_bytes()==(folder/f).read_bytes(),'replay '+f)
        print('Byte-identical CSV files',len(filenames))
    if opt.audit:
        import audit
        report = audit.check_all(opt.workers)
        reference = load(RES/'audit.json')
        if opt.source:
            report['printed_cases'] = audit.printed_again(opt.source)
        else:
            del reference['printed_cases']
        require(report==reference,'audit disagreement')
        print('Alternative implementation agrees',report)


if __name__ == '__main__':
    main()
