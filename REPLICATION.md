# Replication guide

Multi-incumbent protection in sequential testing (MIPST) asks how to replace
several procedures while limiting new errors and acquisition costs. KNOW
denotes knowledge of dependence between test responses when the policy is
chosen. The software for these comparisons is called MIPST-KNOW.

## Quick checks

Use a virtual environment with Python 3.12. We tested the scripts with
CPython 3.12.16 and the versions in `requirements.txt`. Linear programmes
use HiGHS through SciPy. Run from this directory with assertions enabled.

```sh
python -m pip install -r requirements.txt
python reproduce.py
```

Once packages are installed, the default command works offline. It checks
the stored results in `study/results/` against formulas, numerical tolerances
and related tables. It also checks the knitting input digest, recalculates
weighted summaries and prints the matched comparison. It does not refit
policies. The finite witness checks cover the stated examples and depend
on the paper's proofs for general bounds.

Two optional commands also work offline. Each runs the quick checks first.

```sh
python reproduce.py --stress
python reproduce.py --plots
```

The first tests all four combinations of the two formulation switches on
24 small problems against full-outcome optimisation. The second regenerates
the figures in `paper/` from the saved tables. The options can be combined.

## Full reproduction

Use a writable copy of the package to preserve the original tables. The
following command rebuilds the inputs, recomputes all 28 CSV files, runs
the checks including the stress tests and regenerates the figures.

```sh
python reproduce.py --all
```

The first step downloads missing UCI archives into `inputs/`. To use local
copies, place the original archives there as `gas.zip` and `hyd.zip`, or
specify their directory with `python reproduce.py --all --inputs /path/to/inputs`.
The script `study/prepare.py` verifies SHA-256 digests and writes `gas.npz`
and `hyd.npz` in the same folder. The archives and generated arrays are
excluded from this package. With both archives present, the full study
can run offline.

Allow time for several thousand LP solves. Timings depend on the machine
and system load. The driver sets the OpenBLAS, OpenMP and MKL thread
limits to one. The scripts set their random seeds. Tied optima can lead
to different returned policies across solver versions. The envelope
experiments quantify how this affects held-out scores.

## Studies and scripts

All scripts below are in `study/`.

| Study | Main scripts and outputs |
| --- | --- |
| Information bounds | `robust_family.py`, `exact_binary.py`, `disjoint_rows.py`, `overlap_cube.py` and `grouped_parity.py` generate witness and comparison tables. |
| Formulation size and performance | `pool.py`, `leaf_scaling.py` and `price_blocks.py` compare LPs and report dimensions, residuals and repeated timings. See [COMPACT.md](study/COMPACT.md) for the switch definitions and verification methods. |
| Binary tests | `benchmark.py` produces 154 planning and replay rows. `transfer_check.py` checks coverage and brackets the gas threshold. `replay_local.py` refits Wine and Digits. |
| Matched alternatives | `paired_design.py` compares the empirical and robust joint objectives on the original grouping and 20 regroupings. `paired_replay.py` derives paired counts and weighted summaries for the original benchmark. |
| Sampling sensitivity | `planning.py` compares point and interval specifications in 1,200 simulated designs and 22 stratified subsamples, including the full planning sets. Class shares are fixed. |
| Knitting | `textile_check.py` and `knitting_radius.py` use the bundled four-panel counts and fixed references to recompute feasibility, a perturbation threshold and replay scores. See [data notes](study/textile_data/README.md). |
| Alternative optima | `binary_ties.py`, `empirical_ties.py` and `knitting_ties.py` bound replay scores over policies within 1e-8 of their respective planning optima. See [TIES.md](study/TIES.md). |

The three gas logs share one fitted policy per method. Hydraulic rotations
reuse conditions, and the new-lot knitting log is a subset of August.
The replay means are descriptive. Neither regrouping nor repeated timing
provides independent replications of predictive performance.

## Sources

- The computational baseline comes from [MIPST-KNOW at revision b0113ed](https://github.com/kimphuctran/MIPST-KNOW/tree/b0113ed9e961ed8fa5f75bb8792c0a5607720a8e). Use the scripts in this package to reproduce the extensions.
- The UCI Machine Learning Repository provides the [Gas Sensor Array Drift](https://archive.ics.uci.edu/dataset/224/gas+sensor+array+drift+dataset) and [Condition Monitoring of Hydraulic Systems](https://archive.ics.uci.edu/dataset/447/condition+monitoring+of+hydraulic+systems) archives.
- Scikit-learn supplies [Digits](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html) and [Wine](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_wine.html) with the installed package.
- [TEX-KNOW at revision 13f7118](https://github.com/kimphuctran/TEX-KNOW/tree/13f71182d371bda5f34b060d8d91c2ae68bf20f2) supplies the archived panel counts and three fixed reference decisions and costs. Its source is T. Ahmed, [Knitting-dataset, version 1](https://doi.org/10.17632/vs2vjzkw5h.1), Mendeley Data, 2025. The included file covers 81 panel tuples, 3,868 July records and 4,300 August records, including 1,168 new-lot records. Reproduction starts from these aggregates.
