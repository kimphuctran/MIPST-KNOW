# Protecting multiple incumbent procedures in sequential testing under dependence uncertainty

English · [Français](README.fr.md) · [Nederlands](README.nl.md) · [Tiếng Việt](README.vi.md)

[Kim Phuc Tran](https://orcid.org/0000-0002-6005-1497)  
GEMTEX, ENSAIT, Université de Lille, France  
International Research Institute for Artificial Intelligence and Data Science (IAD), Dong A University, Da Nang, Vietnam

Manuscript © 2026 Kim Phuc Tran · [Citation](CITATION.cff) · [Research materials `76592d4`](https://github.com/kimphuctran/MIPST-KNOW/tree/76592d48f85d8db4aef7e0d556c365355505f3d5)

A maintenance team needs one diagnostic procedure for several installations. How many correct diagnoses could it lose if pressure and vibration readings have never been recorded together?

We call the decision problem Multi-Incumbent Protection in Sequential Testing (MIPST). KNOW is short for knowledge of how test results depend on one another when a policy is chosen. The software is called MIPST-KNOW.

[Interactive lab](https://kimphuctran.github.io/MIPST-KNOW/) · [Study results](https://kimphuctran.github.io/MIPST-KNOW/?lang=en#results) · [Replication guide](REPLICATION.md) · [Replication ZIP](downloads/MIPST_COR_Replication.zip)

## What does the planner know?

Suppose two procedures each misdiagnose ten pumps out of a hundred. If the mistakes coincide, switching procedures costs no correct diagnoses. If they occur on different pumps, ten previously correct diagnoses are lost. Separate error rates leave this difference invisible.

A maintenance service must replace several procedures with one policy that stays within budget on every path. Even exact frequencies for every permitted test pair can leave the overlap of errors unknown. How much does that missing knowledge cost?

For each incumbent, harm is the fraction of all cases where that incumbent was correct and the replacement is wrong. Worst harm takes the maximum of these rates. Union harm counts a replacement error once if at least one incumbent was correct. Priced loss adds the cost of information to the classification error rate.

With *m* incumbents, [choosing a policy before learning the joint law](https://kimphuctran.github.io/MIPST-KNOW/?lang=en#gap) can multiply the smallest attainable worst harm by *m*. The bound is attained with three classes, exact binary marginals and [disjoint incumbent test sets](study/results/disjoint_rows.csv), even as the affordable fraction of tests tends to zero. A [two-purchase example](study/results/grouped_parity.csv) gives a ratio of 7/6 when every permitted pair has been measured.

## Explore the experiments

On the [60-test network](https://kimphuctran.github.io/MIPST-KNOW/?lang=en#scale), measuring pairs reduces minimum worst harm from 8.73% to 2.72%. For the six constraints with pairs, [two exact reductions](study/results/price_blocks.csv) cut the linear programme from 9,741 to 4,685 columns. Median total time over five runs fell from 1.632 to 0.355 seconds. Fewer columns can still mean more nonzero coefficients, as the ten-class case shows.

For the [policy comparison](https://kimphuctran.github.io/MIPST-KNOW/?lang=en#benchmark), three incumbents each impose two requirements. Harm must stay within 5% and priced loss must not exceed the incumbent’s. With at most two tests in one group, [robust planning and empirical planning](study/results/paired_design.csv) use the same six requirements. Mean worst harm over eight held-out logs was 8.07% with robust planning and 9.54% with the empirical joint law. The policies met all six requirements on three and two logs respectively. The gas batches share a fit and the hydraulic rotations reuse records.

Minimising priced loss alone gave 20.34% mean worst harm. The robust policy lost fewer correct decisions on seven logs. Five of those differences persisted across [all policies within 10⁻⁸ of their planning optimum](study/TIES.md). The raw-feature benchmark had the lowest mean priced loss.

[Transfer diagnostics](study/results/coverage.csv) show a reversal on hydraulic setting 3. The combined policy loses 19.39% of all cases against its worst reference, compared with 2.05% for loss minimisation. Changing class shares alone cannot explain this reversal. On the [gas planning split](study/results/gas_threshold.csv), protecting priced loss as well as correct decisions raises the estimated minimum tolerance from 4.57% to 5.76%. Run `python reproduce.py --all` to regenerate both analyses.

For [ordered access to knitting records](study/results/textile_check.csv), the July design met all six requirements with exact pair tables. Allowing for sampling uncertainty through simultaneous intervals changed that verdict. At the 5% tolerance the exact-pair policy had worst harm of 3.46% across all August records and 5.90% on the subset of previously unseen lots.

The lab compares 12 policies. The [replication archive](downloads/MIPST_COR_Replication.zip) contains 28 study tables, including the comparison of the two joint objectives. For the website, [a separate script](study/empirical_replay.py) adds [per-incumbent results for the empirical joint rule](study/results/empirical_replay.csv) to the 11 policies in the original benchmark.

The lab also runs offline. Open `index.html` in an extracted copy of this repository. The browser reads the bundled aggregates and evaluates the formulas locally.

## Reproduce

Run from the repository root with Python 3.12 and, for the browser checks, Node.js 24. Keep Python assertions enabled.

```sh
python -m pip install -r requirements.txt
python reproduce.py
node test-lab.js
```

The default checks use the stored results offline. The [replication guide](REPLICATION.md) maps the archive’s CSV files to the scripts that produce them.

| Command | Scope |
|---|---|
| `python reproduce.py --synthetic` | Recompute the analytical examples, finite games, local-table comparisons and scale study. |
| `python reproduce.py --stress` | Check 24 small instances under all four combinations of the two reductions. |
| `python reproduce.py --plots` | Regenerate both figures from the stored tables. |
| `python reproduce.py --all` | Rebuild the study tables from the inputs, verify the results and regenerate the figures. |
| `python build_web.py` | Refresh the lab from the current tables without refitting. |

Full runs overwrite generated results. To reuse existing UCI archives, place the unmodified files in `inputs/` as `gas.zip` and `hyd.zip`, or supply `--inputs /path/to/folder` with `--all`. Missing archives are downloaded. [Preparation](study/prepare.py) verifies both SHA-256 digests. Computation times vary by machine, and solvers can select different policies at ties.

## Methods and diagnostics

The [solver](study/pool.py) indexes local probability tables by incumbent leaves. When every leaf path of an incumbent fits in a bag of the tree decomposition, the priced comparison needs no leaf index. For harm, a single bit recording incumbent correctness suffices. The [implementation](study/COMPACT.md) keeps the smaller representation for harm. Dense graphs can still require exponential space.

- [Small-instance checks](study/results/pool_checks.csv) compare the local solution with a separate full-outcome policy LP. [Scale results](study/results/pool_scale.csv) include treewidth, dimensions, timings and residuals after re-optimising against the recovered policy.
- [Binary witnesses](study/results/exact_binary.csv) distinguish constructive and analytical bounds. At positive marginal widths the reported bounds need not coincide.
- [Replay results](study/results/benchmark.csv) report worst harm (`H`), its three components, union harm, error, expected purchases and priced loss (`J`). A negative `gap` favours the candidate over the lowest incumbent loss. For robust policies, `worst_fit` is the optimisation value over the planning uncertainty set. For the joint objective, values at or below zero mean all fitted requirements are feasible.

Planning constraints apply to the specified set of distributions. They do not certify performance on future records. For example, the joint policy on gas sensors has planning harm of 3.45% and held-out harm of 5.92% on batch 10.

## Data

| Source | Panels and evaluation |
|---|---|
| [UCI Gas Sensor Array Drift](https://archive.ics.uci.edu/dataset/224/gas+sensor+array+drift+dataset) | 16 sensors. Batches 1–6 train the models, batch 7 supplies planning frequencies, and batches 8–10 are replayed separately. |
| [UCI Condition Monitoring of Hydraulic Systems](https://archive.ics.uci.edu/dataset/447/condition+monitoring+of+hydraulic+systems) | 14 sensor channels. The target is internal pump leakage. Cooler settings 3, 20 and 100 rotate through training, planning and evaluation. |
| [Digits](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html) and [Wine](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_wine.html) from scikit-learn | 16 image patches and 13 chemical features, respectively. Stratified splits allocate approximately 50%, 25% and 25% to training, planning and evaluation. |
| [Knitting-dataset](https://doi.org/10.17632/vs2vjzkw5h.1) · [TEX-KNOW](study/textile_data/README.md) | Four panels, 81 response tuples. July provides 3,868 planning records. The 4,300 August records include 1,168 from previously unseen lots. |

See [the benchmark implementation](study/benchmark.py) for exact splits, seeds, incumbent selection and baseline definitions. The repository distributes aggregate results. The source datasets retain their original terms.

## Scientific Knowledge Discovery with HCLM

My aim is to help scientists decide which observation could overturn a working hypothesis and when the evidence warrants a change in practice. Human-Centered Learning Mechanics (HCLM) gives people a way to specify what progress means, what must be protected and when to stop.

### What a prediction leaves open

A black-box predictor can rank likely outcomes. A feature attribution may explain that ranking. Neither the score nor the attribution alone tells us whether another measurement is worth its cost, which earlier decisions a change would overturn or who can approve it.

### How I test a proposed change

Before examining outcomes, state the competing explanations, the feasible tests and the risk limit. Compare the next test with stopping. Record the evidence that would reverse the decision, then let a reviewer accept, defer or reject the change. A predictive component can remain opaque while the decision rule is open to inspection.

### What this lab establishes

This lab studies the planning problem behind that research programme. A policy protects several existing procedures while choosing tests under a hard budget. In the hydraulic data it can satisfy the planning constraints yet lose more correct decisions after the cooler setting changes. This is a reason to require independent checks before adoption.

### Where I would test it next

The strongest opportunities arise where tests compete for scarce time or material. In predictive maintenance, choose a pressure or vibration check to distinguish pump leakage from a change in operating conditions. In environmental monitoring, prioritise a reference sample that could distinguish sensor drift from a real change in water quality. Both uses need prospective trials and measured costs.

[HCLM paper](https://arxiv.org/abs/2605.22940) · [Interpretable models and black boxes](https://arxiv.org/abs/1811.10154) · [Research programme](https://sites.google.com/view/kim-phuc-tran)
