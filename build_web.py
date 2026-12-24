"""Bundle only aggregate tables for the offline site. No external requests."""
from pathlib import Path
import argparse
import csv
import json

ROOT = Path(__file__).resolve().parent


def read(folder, stem):
    with (folder / (stem + '.csv')).open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def bundle(folder):
    scale = {}
    for row in read(folder,'pool_scale'):
        n = row['n']
        tag = row['info'] + '_' + row['mode']
        run = scale.setdefault(n,{})
        run[tag] = round(float(row['value']),12)
        if tag == 'pairs_combined':
            run.update(local=int(row['variables']),full=row['full_variables'],
                       states=int(row['states']),width=int(row['treewidth']),
                       seconds=round(sum(float(row[a+'_s']) for a in ('build','solve','verify')),6))
    checks = read(folder,'pool_checks')
    gap = max(abs(float(r['gap'])) for r in checks)
    columns = ['H','union','H1','H2','H3','err','tests','J','gap','worst_fit']
    data = {}
    for row in read(folder,'benchmark'):
        tag = row['dataset']
        result = data.setdefault(tag,{
            **{name:int(row[name]) for name in ['panels','classes','train','plan']},
            'refs':row['refs'].split('|'),'raw':row['raw_pair'],'targets':{}
        })
        dest = result['targets'].setdefault(row['target'],{
            'count':int(row['rows']), 'policies':{}
        })
        dest['policies'][row['policy']] = [
            round(float(row[c]),12) if row[c] else None for c in columns
        ]
    return dict(scale=scale,checks=len(checks),gap=gap,columns=columns,data=data)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',nargs='?',type=Path,default=ROOT/'study'/'results')
    values = bundle(parser.parse_args().folder)
    content = json.dumps(values, allow_nan=False, separators=(',',':'))
    (ROOT/'lab-data.js').write_text(
        '// Aggregate results from build_web.py. Full LP dimensions use decimal strings.\n'
        'globalThis.MIPST_DATA='+content+';\n', encoding='utf-8')
