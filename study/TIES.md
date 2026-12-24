# Sensitivity to the choice of a planning solution

The scripts study the full set of legal randomised policies whose planning
objective is no greater than the optimum plus 1e-8 in the original objective
units. The models are fixed before evaluating any held-out outcome. The
evaluation data enter only when computing the range of possible replay
scores over the specified set. No policy is selected from these diagnostics.

Run the following checks from the replication root with assertions enabled.

```sh
python study/check_ties.py
python study/knitting_ties.py
python study/binary_ties.py /path/to/inputs
python study/check_ties.py
```

The first command checks the supplied summaries offline. The next two
commands regenerate them. Knitting uses the bundled input and results from
`study/textile_check.py`. The binary study uses the prepared `gas.npz` and
`hyd.npz` files from `study/prepare.py` and the table from
`study/benchmark.py`. It refits the stumps and reconstructs the reference
rules. The selection of near-optimal policies requires only planning data
after those training steps. Use the same software versions as the main study.

## Optimising the diagnostic criteria

Each legal history has a nonnegative realisation flow for every action.
Flow leaving the root sums to one. Each test sends the entire weight of
its action to each response child. Compatible terminal flows are summed
to obtain each prediction probability, conditional on a complete response
tuple. This yields a linear representation of all replay scores against a
fixed reference.

For each policy, H is the maximum of the three harm rates. The gap is the
candidate's priced loss less the best incumbent priced loss on the same log.
Z is the larger of H minus the common tolerance and the gap. A nonpositive
Z means all six requirements are met on that log. The stored returned
values use the original replay. The minimum of a maximum of several linear
forms uses one epigraph variable, while its maximum is the largest of the
individual maxima. Each measure and direction has its own optimisation.
The numerical minimum of Z can exceed the maximum of the separate minima
because different policies may achieve them. Averages of the separate
bounds are outer bounds for averages of the replay scores since three gas
logs share one fit. These ranges reflect policy choice at a given planning
tolerance, with no sampling interpretation.

## Binary menus

The combined criterion minimises the worst of all six violations over all
laws consistent with the within-group tables. The comparator minimises
empirical priced loss. A complete terminal event in these designs uses no
more than two tests in one group. Thus both error and expected expenditure
of a fixed policy follow from the observed planning tables. For a given
reference, let the binary flag denote whether it is correct. Its joint
distribution with the class is determined by the pair used by the
reference. The alternative LP in `binary_ties.py` uses, in each group,
masses on the class, the complete group assignment and this flag. In the
reference's own group the flag follows deterministically from the class and
the pair. All other groups share the prescribed class-by-flag totals.
These conditions are sufficient because the group assignments can be joined
by conditional independence given the class and flag. Single-bit means and
products of two bits together with class totals determine all required
pair tables. Assign root stops to group zero to count them exactly once.

For each reference, the worst harm is obtained from a linear programme in
these masses. Dualising it gives an upper bound on the harm as a family of
linear constraints on the flow and dual variables. Each reference has
its own certificate. The optimiser agrees with the original planning
objective. For every endpoint, the policy is checked against separate
primal adversaries using the same reduced group description. The script
saves 16 rows in `results/binary_ties.csv`, one for each log and planning
rule. The optional switch `--hyd3-only` checks the single reversal and
leaves the table unchanged.

## Empirical joint comparator

Run `python study/empirical_ties.py` to validate the eight empirical joint
envelopes against the original grouping in `paired_design.csv`. Use
`python study/empirical_ties.py /path/to/inputs` after regenerating that
table to recompute the envelopes from prepared inputs. This comparator uses
the observed planning joint distribution for the same three harms and
three priced gaps. The largest gap is against the incumbent with the
lowest empirical priced loss, so a single loss inequality suffices.
Results are stored in `study/results/empirical_ties.csv`.

## Knitting

The cap is one credit. The four settings are exact and interval pairs at a
5% tolerance, and exact pairs and exact full joint information at a 3%
tolerance. The 198-cell adjustment is used for the interval fit. All use
the observed July class weights. The complete model represents the 81
response tuples and three classes directly. Six dual certificates bound
the three harms and three priced differences. If a score has vector Fz
on these outcomes for flow z and the ambiguity set is given by A f <= b,
E f = p and f >= 0, we impose A' u + E' v >= Fz with u >= 0, v unrestricted
and b' u + p' v <= t plus the appropriate tolerance. The smallest t is the
planning optimum. Fixing an upper bound on t at that value plus 1e-8 leaves
the near-optimal flow set. For every endpoint the six corresponding primal
adversarial LPs are solved again. Eight rows in `results/knitting_ties.csv`
refer to the August log and its new-lot subset.

All three computations use HiGHS through SciPy with primal and dual feasibility
tolerances of 1e-10. The regenerated planning optima must match the source
tables within 1e-9, and the maximum violation of each extremal policy must
respect the near-optimum bound with an additional 1e-9 numerical allowance.
