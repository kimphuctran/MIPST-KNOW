# Four-panel knitting aggregates

The only data file used by `../textile_check.py` is an unchanged copy of
`study/results/frontier_inputs.json` in Kim Phuc Tran's
[TEX-KNOW replication project](https://github.com/kimphuctran/TEX-KNOW).
The file was generated there by `study/frontier.py`. Its SHA-256 digest is
`0eae4ece5050fe4383efc243bee4d4c8764c32d2d2c41f4af01ab6ceb3e1ca73`.

The underlying source is T. Ahmed, *Knitting-dataset*, version 1 (2025),
Mendeley Data, [doi:10.17632/vs2vjzkw5h.1](https://doi.org/10.17632/vs2vjzkw5h.1).
TEX-KNOW uses the original workbook and the fields specified by its panel
catalogue. This folder contains no individual records or lot identifiers.

## What is reused

The target is the class of recorded fabric mass per unit area, in grams per
square metre. The categories are at most 140, above 140 up to and including
200, and above 200. Each panel yields one predicted category from classifiers
fitted to 4,401 June 2022 records. The 81 possible tuples occur in lexicographic
order by machine, construction, yarn and stitch. The data contain joint counts
for each tuple and true class. July provides 3,868 planning records, with class
totals 1,077, 1,789 and 1,002. August contains 4,300 records. The 1,168 new-lot
records form a subset of August. The two evaluation groups overlap.

The three archived procedures were derived with the July model in TEX-KNOW.
G1 is greedy under ordered access. L0 acquires any mandatory prerequisite and
replicates the original greedy procedure's predictions. P0 uses L0's purchased
panels and predicts with the posterior mode using every observed message.
Construction must be read before yarn. Every panel costs 0.25 credit, with
price 0.10 per credit. These costs and the prerequisite are study assumptions.
The script verifies equivalent terminal partitions against the stored decisions
and costs for all 81 tuples. It uses no August labels during optimisation.

## What is recomputed

From the replication root, run `python study/textile_check.py`. The output is
`study/results/textile_check.csv`. The new optimisation minimises the worst of
three harm excesses and three priced-loss gaps. It reuses the archived
incumbents and uses the unsmoothed July class proportions and frequencies.
The candidate may stop or buy any permissible panel up to the cap.
The main specification uses a cap of 1 credit, harm tolerance 0.05 and zero
permitted priced deterioration. Separate checks tighten the cap to 0.75 or
the harm tolerance to 0.03. Each solution is checked against an independent
LP over all complete tuples, and its actions are integrated over every tuple
before scoring. Tied fitted policies can give different replay scores.

* `single` uses each panel separately. `pairs` adds all six pairs.
  `full` fixes the four-panel joint empirical table.
* `point` specifies equalities. `band` applies two-sided Clopper-Pearson
  limits with total tail probability 0.05 divided by the number of measured
  conditional cells (36 or 198) within each specification. `common_band`
  keeps the 198-cell adjustment even for singleton constraints to compare
  nested sets. The ordinary 36-cell and 198-cell bands need not be nested.
* `psi` is the maximum violation at the optimum. Values at or below zero
  imply feasibility on that planning set. `independent_psi` reports the
  full-enumeration check. `agreement` is the absolute difference.
* Per-log columns are the three reference-specific harm rates, their maximum
  H, the candidate's expected spend, its priced loss J and its excess over
  the least costly incumbent in priced loss. Rates integrate over randomisation
  and use all cases in the respective log as their denominator.

The interval calculations quantify sensitivity to uncertain conditional cells
at fixed empirical class shares. A 95% simultaneous interpretation requires
independent sampling within each class from the population of interest and
a fixed panel map. The production records may be clustered by lot or day.
The intervals do not account for class-share uncertainty, shifts across months
or selection of these historical workflows. The August replay is descriptive.
