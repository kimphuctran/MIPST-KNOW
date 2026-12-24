"""Small independent stress tests for the representation selector.

Run python study/check_compact.py. Uses fixed random seeds, no external
data and no file writes. Cases include zero class mass, a constant rule,
nonbinary outcomes, a zero budget, a reference with adaptive leaf scopes,
a reference that exceeds the budget, and each combination of switches.
"""
from itertools import product
from price_blocks import np, full, solve, policy_check


def case(seed):
    rng = np.random.default_rng(6259 + seed)
    sizes = [2, 2, 3, 2]
    k = 3
    p = rng.dirichlet(np.ones(k))
    if seed % 3 == 0:
        p[0] = 0
        p /= p.sum()
    tuples = np.array(list(product(*(range(v) for v in sizes))))
    conditional = rng.dirichlet(np.ones(len(tuples)), size=k)
    moments = {}
    width = (0, .015)[seed % 2]
    scopes = [(0, 1), (0, 2)] if seed % 2 == 0 else [(0,), (1,), (2,), (3,)]
    for scope in scopes:
        dims = tuple(sizes[i] for i in scope)
        code = np.ravel_multi_index(tuple(tuples[:, scope].T), dims)
        mu = conditional @ np.eye(np.prod(dims))[code]
        moments[scope] = np.clip(mu-width, 0, 1), np.clip(mu+width, 0, 1)
    refs = [[((-1,)*4, 1, 0.)]]
    for j in (1, 2, 3):
        leaves = []
        for a in range(2):
            pattern = [a, -1, -1, -1]
            if j == 1:
                leaves.append((tuple(pattern), int(rng.integers(k)), 1.))
                continue
            idx = (1 + a) if j == 2 else 3
            for b in range(sizes[idx]):
                pattern[idx] = b
                leaves.append((tuple(pattern), int(rng.integers(k)), 2.))
        refs.append(leaves)
    return dict(sizes=sizes, prior=p, costs=[1]*4, budget=seed % 4,
                prereq=[0, 1, 1, 0], refs=refs, moments=moments,
                price=.01*(seed % 5), tau=[.01,.02,.03,.04],
                epsilon=[.005,.002,.001,0.])


def check():
    dv, dp = [], []
    seen = set()
    for seed in range(24):
        args = case(seed)
        optimum = full(**args)[0]
        for prices, bits in product([True,False], repeat=2):
            result = solve(**args, untag_prices=prices, bit_harm=bits)
            stats = result['stats']
            if prices and bits:
                seen.add((stats['untagged_prices'], stats['bit_harm']))
            value = policy_check(args, result['policy'])
            dv.append(abs(stats['value']-optimum))
            dp.append(abs(value-optimum))
    assert len(dv) == len(dp) == 96
    assert max(dv) < 1e-8 and max(dp) < 1e-8
    # Some covered blocks favour the original leaf representation,
    # some benefit from a binary correctness tag, some lack coverage.
    assert any(p < 4 for p,b in seen) and any(p == 4 for p,b in seen)
    assert any(b == 0 for p,b in seen) and any(b > 0 for p,b in seen)
    print('96 checks on 24 small instances. Max value and policy gaps',max(dv),max(dp))


if __name__ == '__main__':
    check()
