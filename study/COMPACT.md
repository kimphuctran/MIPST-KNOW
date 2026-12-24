# Compact comparison blocks

The solver in `study/pool.py` has two independent options. Both default to
`False`, so the original experiments use a separate reference-leaf index for
every obligation. Changing representation can affect the particular optimiser
returned at a tie. The comparisons below concern objective values.

`untag_prices=True` uses ordinary class-specific bag tables for a priced-loss
comparison when each reference leaf fixes tests contained in some existing bag.
A different containing bag can serve each leaf. The reference loss is a sum
over leaf probabilities and appears in the objective. This change leaves the
graph and the other comparisons unchanged.

`bit_harm=True` uses a binary correctness indicator in a harm comparison when
all leaf scopes fit and the two copies of the bag tables require fewer raw
columns than the leaf representation. For each leaf, one containing bag
enforces the correct indicator through zero upper bounds on inconsistent
entries. The separator equations preserve each indicator separately. Every
complete tuple belongs to exactly one leaf, so the indicator is determined by
the tuple and its class. Only the copy for a correct reference contributes to
the new-error terms.

Eligibility depends on which coordinates the reference uses. An incumbent may
exceed the candidate budget and still have a suitable bag. If any leaf of an
incumbent has no containing bag, both comparisons with that incumbent keep
the reference-leaf representation.

## Commands

Run these commands from the replication root with Python assertions enabled.

```sh
python study/price_blocks.py --check
python study/check_compact.py
python study/price_blocks.py
```

The first command checks the three shipped CSV files without solving LPs. The
second solves 24 small cases for all four combinations of the two switches.
The cases include zero class mass, a zero budget, a constant decision,
adaptive reference paths, unequal alphabet sizes and missing coverage.
The third regenerates the CSV files and reruns the checks.

## Reproduction files

- `price_blocks_small.csv` compares the original leaf formulation
  (`tagged`), ordinary priced-loss tables (`prices`) and both options
  (`both`) against an independent full-outcome policy LP. The first 24
  settings use the seven- and eight-test routing examples. The six other
  settings use three tests with alphabet sizes 2, 3 and 2. A one-test
  budget excludes both two-test references. Only the first reference's pair
  lies in a bag. Each `checked_*` value comes from evaluating the returned
  policy on complete tuples, then optimising a separate full-atom adversary
  for each class and comparison.
- `price_blocks_runs.csv` stores five repetitions of eleven settings for
  each of the three variants. Each variant receives one unrecorded warm-up
  on the 15-test paired menu. In each repetition a seeded generator shuffles
  the settings and then shuffles the variants within each setting. A row is
  one optimisation, including a separate maximisation of the adversary's
  payoff against the normalised policy. The `separated` entry records that
  maximisation. Timings are machine-dependent.
- `price_blocks.csv` contains the dimension counts, objective, maximum
  residual and median times per case and variant. The total is the median
  of the per-run sums of assembly, main solve and verification times.
  The three separately reported component medians need not sum to this value.

The count of variables includes every allocated column, including those with
a zero upper bound. Matrix rows and nonzeros refer to equality and inequality
matrices before presolve. Variable bounds and the objective are separate.
Dimensions describe the formulation, while actual memory use also depends on
solver operations. In the ten-class grouped example, the bit representation
shrinks the column count but increases the matrix nonzeros relative to the
price-only change. The two median times there are close.
