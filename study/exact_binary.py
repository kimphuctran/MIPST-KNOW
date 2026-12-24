"""Sharp information gap, exact binary marginals and a common pathwise cap.

Only SciPy and NumPy are required. No fitting or record files are used.
The codes below are fully specified binary vectors. The algorithm verifies
all conditional singleton probabilities of the proposed witness laws and
constructs two distinct LPs on accepted pairs. Necessary marginal inequalities
give an outer LP, not a general description of the set of laws. At width zero
matching constructive lower bounds make the reported optima exact. At a
positive width the output explicitly distinguishes bounds from optima.
"""
from functools import lru_cache
from pathlib import Path
from fractions import Fraction
import csv
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

OUT = Path(__file__).resolve().parent / 'results'
D = .45
P = np.array([D, D, 1-2*D])
TOL = 1.e-8


@lru_cache(None)
def instance(m):
    """Build the code, each pair's positive requirements and the query plan."""
    if m < 2:
        raise ValueError('At least two references are needed')
    pairs = [(a, b) for a in range(m) for b in range(m) if a != b]
    a, b = np.array(pairs).T
    count, r = len(pairs), (len(pairs)-1).bit_length()
    ids = ((np.arange(count)[:, None] >> np.arange(r)) & 1)
    # Row (a,b), column (i,j). Each T column selects one row per b.
    T = ((a[:, None] == a) | ((b[:, None] == a) & (a[:, None] == b))).astype(int)
    S = ((b[:, None] == a) | ((a[:, None] == a) & (b[:, None] == b))).astype(int)
    assert np.all(T.sum(1) == m) and np.all(S.sum(1) == m)
    gate = np.ones((count, 1), dtype=int)
    code = np.hstack([gate, ids, T, S])
    n, cap = code.shape[1], 1+r+2*m
    queries = []
    for row in code:
        query = [*range(r+1), *(r+1+np.flatnonzero(row[r+1:]))]
        assert len(set(query)) == len(query) == cap <= n
        queries.append(query)
    # On a rejected tuple the references predict 2. On accepted pairs only
    # references b and a predict the two ordinary labels, respectively.
    R = np.where(np.arange(m)[:, None] == b, 0,
                 np.where(np.arange(m)[:, None] == a, 1, 2))
    t = np.full(count, .5/(m-1))
    u = np.full(count, .5)
    prefix = np.full(r+1, .5)
    mu = np.array([np.r_[prefix, t, u], np.r_[prefix, u, t], np.zeros(n)])
    return a, b, R, code, queries, mu, cap


def decode(x, queries, r):
    """Gate and ID, then only the 2m prescribed tests. Return -1 on rejection."""
    if not x[0]:
        return -1
    e = sum(int(bit) << i for i, bit in enumerate(x[1:1+r]))
    if e >= len(queries):
        return -1
    return e if np.all(x[queries[e][1+r:]]) else -1


def verify_witnesses(m, width):
    """Check all m full laws including filler atoms, in O(m^4) space or less."""
    a, b, R, code, queries, centre, cap = instance(m)
    count = len(a)
    alpha = .5+width
    r = (count-1).bit_length()
    assert decode(np.zeros(code.shape[1], int), queries, r) == -1
    assert all(decode(x, queries, r) == e for e,x in enumerate(code))
    masses = np.zeros((m, 3, count))
    max_shift = 0.
    for j in range(m):
        for h, filter_ in enumerate([b == j, a == j]):
            chosen = code[filter_]
            # Filler flips the ID and the unconstrained-at-1/2 block. Zero
            # entries on the sparse block leave the rare marginal intact.
            filler = 1-chosen
            start = 1+r+h*count
            filler[:, start:start+count] = 0
            assert not filler[:, 0].any()
            assert all(decode(x, queries, r) == -1 for x in filler)
            marginal = alpha*chosen.mean(axis=0)+(1-alpha)*filler.mean(axis=0)
            max_shift = max(max_shift, float(abs(marginal-centre[h]).max()))
            masses[j, h, filter_] = P[h]*alpha/(m-1)
            assert np.all(R[j, filter_] == h)
    assert max_shift <= width+TOL
    # Uniform mixture of (index,law) forces unavoidable error on each coded
    # pair even after every test. Non-coded ordinary atoms are never correct
    # for any reference, and all-zero class 2 can be protected perfectly.
    weighted = masses.mean(axis=0)
    lower = float((weighted.sum(0)-weighted.max(0)).sum())
    np.testing.assert_allclose(lower, D*alpha, atol=TOL, rtol=0)
    return weighted, lower, max_shift


def known_witness(m, average):
    """Independent primal: choose label probabilities on the witness mixture."""
    a, b, R, code, queries, centre, cap = instance(m)
    n = len(a)
    harm = average[R, np.arange(n)][:,:,None] * (R[:,:,None] != np.arange(3))
    sol = linprog(np.r_[np.zeros(3*n),1.],
                  np.c_[harm.reshape(m,-1),-np.ones(m)], np.zeros(m),
                  np.c_[np.repeat(np.eye(n),3,axis=1),np.zeros(n)],np.ones(n))
    if not sol.success:
        raise ArithmeticError(sol.message)
    return sol.fun


def outer_lp(m, width, informed_weights=None):
    """Upper bound V, or the informed game at one fixed vector of weights.

    Atom variables refer to accepted events, not just the canonical full
    vector. A forced bit consumes its singleton capacity. Dropping all other
    restrictions enlarges nature's set. The decision maker uses only the
    accepted pair, obtainable within the common cap, and predicts 2 outside.
    """
    a, b, R, code, queries, centre, cap = instance(m)
    count = len(a)
    informed = informed_weights is not None
    L = 1 if informed else m
    w = np.asarray(informed_weights) if informed else None
    upper = np.minimum(centre+width, 1)
    lower = np.maximum(centre-width, 0)
    q = np.arange(L*3*count).reshape(L,3,count) + L
    z = np.arange(count)+L+q.size
    dim = int(z[-1])+1
    row, col, val = [], [], []

    def add(terms):
        index = 0 if not row else row[-1]+1
        for c, v in terms:
            if v:
                row.append(index)
                col.append(int(c))
                val.append(float(v))

    for j in range(L):
        for h in range(3):
            # Gate=1 is required at every accepted pair.
            for i in range(code.shape[1]):
                for bit in (1,0) if 1 <= i <= (count-1).bit_length() else (1,):
                    ids = np.flatnonzero(code[:,i] == bit)
                    if len(ids):
                        bound = upper[h,i] if bit else 1-lower[h,i]
                        add([(j,-P[h]*bound)]+[(k,1) for k in q[j,h,ids]])
    for e in range(count):
        for stop in range(3):
            terms = [(z[e],1.)]
            if informed:
                terms += [(q[0,h,e], -w[R[:,e]==h].sum()) for h in range(3) if h != stop]
            else:
                terms += [(q[j,R[j,e],e], -1.) for j in range(m) if R[j,e] != stop]
            add(terms)
    A = coo_matrix((val,(row,col)),shape=(row[-1]+1,dim)).tocsr()
    c = np.zeros(dim)
    c[z] = -1
    sol = linprog(c,A,np.zeros(A.shape[0]),np.r_[np.ones(L),np.zeros(dim-L)][None,:],[1.],
                  options={'primal_feasibility_tolerance':1e-9,
                           'dual_feasibility_tolerance':1e-9})
    if not sol.success:
        raise ArithmeticError(sol.message)
    return -sol.fun


def check(m, width):
    a, b, R, code, queries, centre, cap = instance(m)
    avg, lo_v, shift = verify_witnesses(m,width)
    lo_w = known_witness(m,avg)
    up_v = outer_lp(m,width)
    fair = D*(.5+width)+P[2]*width
    # Analytical all-weight upper bound via the two swapped AM–GM inequalities.
    up_w = D*(.5+(m-1)*width)/m + P[2]*width
    np.testing.assert_allclose(lo_w, D*(.5+width)/m, rtol=0, atol=TOL)
    if lo_v > up_v+TOL or up_v > fair+TOL or lo_w > up_w+TOL:
        raise ArithmeticError('Analytical bound failed')
    uniform = outer_lp(m,width,np.ones(m)/m)
    rng = np.random.default_rng(20261224+m)
    samples = [outer_lp(m,width,rng.dirichlet(np.full(m,scale)))
               for scale in (.3,1.,10.)]
    if uniform+TOL < lo_w or max(samples+[uniform]) > up_w+TOL:
        raise ArithmeticError('Informed upper bound failed a numerical probe')
    if width == 0:
        exact = Fraction(9,40)
        np.testing.assert_allclose([lo_v,up_v,lo_w,up_w,uniform,lo_v/lo_w],
                                  [float(exact),float(exact),float(exact/m),
                                   float(exact/m),float(exact/m),m],rtol=0,atol=TOL)
    return dict(m=m,n_binary=code.shape[1],budget=cap,accepted_pairs=len(a),
                half_width=width,witness_max_marginal_change=shift,
                V_witness_lower=lo_v,V_outer_lp_upper=up_v,W_witness_lp_lower=lo_w,
                W_analytic_upper=up_w,W_uniform_weights_outer_lp=uniform,
                W_largest_of_three_random_weight_probes=max(samples),
                ratio_certified_lower=lo_v/up_w,ratio_universal_upper=m)


def main():
    OUT.mkdir(exist_ok=True)
    records = [check(m,width) for m in (2,3,4,5,6,8,10)
               for width in (0.,.001,.01,.05,.1,.25)]
    with (OUT/'exact_binary.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f, fieldnames=records[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)
    print(f'Checked {len(records)} sharp binary designs and sensitivity scenarios.')
    for row in records:
        if row['half_width']==0:
            print('m={m} n={n_binary} B={budget} V={V_witness_lower:.8g} '
                  'W={W_witness_lp_lower:.8g} ratio={ratio_certified_lower:.8g}'.format(**row))


if __name__ == '__main__':
    main()
