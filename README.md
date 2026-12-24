# Multi-Incumbent Protection in Sequential Testing

**English** · [Français](README.fr.md) · [Nederlands](README.nl.md) · [Tiếng Việt](README.vi.md)

Kim Phuc Tran · GEMTEX, ENSAIT, Université de Lille

A maintenance team needs one diagnostic procedure for several installations. How many correct diagnoses could it lose if pressure and vibration readings have never been recorded together?

Multi-Incumbent Protection in Sequential Testing (MIPST) is the decision problem. KNOW is short for knowledge of how test results depend on one another when the policy is chosen. We call the software MIPST-KNOW.

[Interactive lab](https://kimphuctran.github.io/MIPST-KNOW/) · [Code](https://github.com/kimphuctran/MIPST-KNOW) · [Aggregate results](study/results/)

## What does the planner know?

Suppose two procedures each misdiagnose ten pumps out of a hundred. If the mistakes coincide, switching procedures costs no correct diagnoses. If they occur on different pumps, ten previously correct diagnoses are lost. Separate error rates leave this difference invisible.

A maintenance service must replace several procedures with one policy that stays within budget on every path. Even exact frequencies for every permitted test pair can leave the overlap of errors unknown. How much does that missing knowledge cost?

For each incumbent, harm is the fraction of all cases where that incumbent was correct and the replacement is wrong. Worst harm takes the maximum of these rates. Union harm counts a replacement error once if at least one incumbent was correct. Priced loss adds the cost of information to the classification error rate.

With m incumbents, choosing the policy before learning the joint distribution can multiply the smallest worst-case harm by as much as m. A family of binary tests attains this bound. The solver keeps a separate table index for each terminal leaf of an incumbent, so its path need not enlarge the graph used to compute the policy.

The three experiments compare individual and paired observations, replay policies under different operating conditions and vary the number of incumbents to show the information bound.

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

[Transfer diagnostics](study/results/coverage.csv) show a reversal on hydraulic setting 3. The combined policy loses 19.39% of all cases against its worst reference, compared with 2.05% for loss minimisation. Changing class shares alone cannot explain this reversal. On the [gas planning split](study/results/gas_threshold.csv), protecting priced loss as well as correct decisions raises the estimated minimum tolerance from 4.57% to 5.76%. Run `python reproduce.py --all` to regenerate both analyses.

## Explore the experiments

- [Computational scale](https://kimphuctran.github.io/MIPST-KNOW/#scale) compares individual and paired information on synthetic networks with 15 to 60 binary tests. In the 60-test design, paired information reduces minimum worst harm from 8.73% to 2.72%. The six-constraint programme uses 9,741 variables. Its efficiency depends on the network structure.
- [Policy replay](https://kimphuctran.github.io/MIPST-KNOW/#benchmark) compares eleven policies on eight held-out samples. Each policy may acquire at most two panels within one group. Prices, grouping and the 5% joint tolerance are experimental choices. The raw-feature baseline receives richer measurements than the one-bit policies.
- [Information gap](https://kimphuctran.github.io/MIPST-KNOW/#gap) illustrates how much protection can change when the designer learns the dependence law before choosing a policy. In the binary construction with exact marginals, the ratio of worst-case rates equals the number of incumbents. The test menu and budget grow with that number.

The lab also runs offline. Open `index.html` in an extracted copy of this repository. The browser reads the bundled aggregates and evaluates the formulas locally.

## Reproduce

Run from the repository root with Python 3.12 and, for the browser checks, Node.js 24. Keep Python assertions enabled.

```sh
python -m pip install -r requirements.txt
python reproduce.py
node test-lab.js
```

The default checks use the shipped tables. They cover 42 binary construction settings, 72 independent LP comparisons, 16 structured runs and 154 application rows including planning splits.

| Command | Scope |
|---|---|
| `python reproduce.py --synthetic` | Recompute the analytical examples, finite games, local-table comparisons and scale study. |
| `python reproduce.py --all` | Also prepare the two UCI archives, fit and replay the policies, regenerate the comparison plot and rebuild the lab data. |
| `python build_web.py` | Refresh `lab-data.js` from the current CSVs without refitting. |

Full runs overwrite generated results. To reuse existing UCI archives, place the unmodified files in `inputs/` as `gas.zip` and `hyd.zip`, or supply `--inputs /path/to/folder` with `--all`. Missing archives are downloaded. [Preparation](study/prepare.py) verifies both SHA-256 digests. Computation times vary by machine, and solvers can select different policies at ties.

## Methods and diagnostics

[The local solver](study/pool.py) represents the adversary's joint law with tables over overlapping test sets, tagged by the incumbent's terminal leaf. Matching distributions on shared coordinates allow these tables to be combined into a global law. The candidate can use any legal decision tree, including randomised choices. The formulation is exact for the specified constraints. A dense pattern of accessible tests or measured pairs can still require exponential space.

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

See [the benchmark implementation](study/benchmark.py) for exact splits, seeds, incumbent selection and baseline definitions. The repository distributes aggregate results. The source datasets retain their original terms.
