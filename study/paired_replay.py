"""Descriptive comparisons using the replay log, with no fitting or downloads.

From the replication root run
    python study/paired_replay.py
The default input and output directory is study/results. Optional
--input and --output permit read-only comparisons of archived results.
"""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
METRICS = ['H', 'union', 'err', 'tests', 'J']
KEY = ['dataset', 'target']
TOL = 2.e-7


def pairs(frame):
    """Reconstruct expected 2x2 correctness tables from marginal error and harm.

    The first bit is incumbent correctness and the second is candidate
    correctness. Every mass is a fraction of all records. Randomised rules
    contribute their conditional probabilities of a correct or wrong action.
    No joint coupling of two randomised policies is used.
    """
    for (name, tag), block in frame.groupby(KEY, sort=False):
        assert block['rows'].nunique() == block['refs'].nunique() == 1
        log = block.set_index('policy', verify_integrity=True)
        for j in (1, 2, 3):
            ref = f'R{j}'
            e_ref = log.at[ref, 'err']
            assert abs(log.at[ref, f'H{j}']) < TOL
            for key, row in log.iterrows():
                e = row['err']
                lost = row[f'H{j}']
                gained = lost + e_ref - e
                table = [e - lost, gained, lost, 1. - e_ref - lost]
                assert min(table) >= -TOL and abs(sum(table) - 1.) < TOL
                yield dict(dataset=name, target=tag, rows=row['rows'], incumbent=ref,
                           policy=key, both_wrong=table[0], newly_correct=gained,
                           newly_wrong=lost, both_correct=table[3],
                           correctness_changed=lost + gained,
                           error_change=e - e_ref, priced_change=row.J - log.at[ref, 'J'])


def summarise(frame):
    """Compute each environment's maximum first, then aggregate environments."""
    test = frame[frame.target != 'plan'].copy()
    test['source'] = test.dataset.str.replace(r'^hyd\d+$', 'hyd', regex=True)
    env = test[KEY + ['source', 'rows']].drop_duplicates().set_index(KEY, verify_integrity=True)
    assert len(env) == 8 and env.source.value_counts().to_dict() == {
        'gas': 3, 'hyd': 3, 'digits': 1, 'wine': 1}
    sources = sorted(set(env.source))
    unit = pd.Series(1., index=env.index)
    per_source = unit / env.groupby('source').source.transform('size')
    weights = {'equal_environments': unit, 'by_target_size': env['rows'],
               'equal_datasets': per_source}
    for source in sources:
        weights['only_' + source] = per_source * (env.source == source)
        weights['omit_' + source] = per_source * (env.source != source)
    for rule, w in weights.items():
        w = w / w.sum()
        assert abs(w.sum() - 1) < TOL
        means = {}
        for key, block in test.groupby('policy'):
            vals = block.set_index(KEY, verify_integrity=True)[METRICS].reindex(w.index)
            assert not vals.isna().any().any()
            means[key] = vals.mul(w, axis=0).sum(axis=0)
        for key, mean in means.items():
            yield dict(weighting=rule, policy=key, **mean.to_dict(),
                       H_minus_loss=mean.H - means['minJ'].H,
                       H_minus_raw=mean.H - means['raw_fixed'].H,
                       J_minus_loss=mean.J - means['minJ'].J,
                       J_minus_raw=mean.J - means['raw_fixed'].J)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, default=HERE / 'results' / 'benchmark.csv')
    parser.add_argument('--output', type=Path, default=HERE / 'results')
    args = parser.parse_args()
    frame = pd.read_csv(args.input, dtype={'target': str})
    assert not frame.duplicated(KEY + ['policy']).any()
    assert len(frame) == 154
    np.testing.assert_allclose(frame.H, frame[['H1', 'H2', 'H3']].max(axis=1), atol=TOL, rtol=0.)
    np.testing.assert_allclose(frame.J, frame.err + .02 * frame.tests, atol=TOL, rtol=0.)
    assert ((frame.H <= frame.union + TOL) & (frame.union <= frame.err + TOL)).all()
    comp = pd.DataFrame(pairs(frame))
    summary = pd.DataFrame(summarise(frame))
    args.output.mkdir(parents=True, exist_ok=True)
    comp.to_csv(args.output / 'paired_correctness.csv', index=False, float_format='%.12f')
    summary.to_csv(args.output / 'replay_weighting.csv', index=False, float_format='%.12f')
    print(summary.query('policy == "joint"').to_string(index=False))
    print(comp.query('dataset == "hyd3" and target == "3" and incumbent == "R1" '
                     'and policy in ["joint","minJ"]').to_string(index=False))


if __name__ == '__main__':
    main()
