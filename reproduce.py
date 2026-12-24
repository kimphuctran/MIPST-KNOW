"""Check the supplied tables offline or rebuild the complete computational study."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
STUDY = ROOT / "study"
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", OPENBLAS_NUM_THREADS="1",
           OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", MPLBACKEND="Agg")


def run(script, *args):
    print(f"\nRunning {script}", *args, flush=True)
    subprocess.run([sys.executable, "-B", script, *args], cwd=STUDY, env=ENV, check=True)


def rebuild(inputs):
    (STUDY / "results").mkdir(exist_ok=True)
    for script in ("prepare", "benchmark", "transfer_check", "paired_design",
                   "binary_ties", "empirical_ties", "empirical_replay"):
        run(script + ".py", inputs)
    for script in ("robust_family", "exact_binary", "disjoint_rows", "overlap_cube",
                   "grouped_parity", "pool", "leaf_scaling", "price_blocks",
                   "replay_local", "planning", "paired_replay", "textile_check",
                   "knitting_radius", "knitting_ties"):
        run(script + ".py")


def verify():
    run("verify.py")
    run("check_witnesses.py")
    run("check_leaf_scaling.py")
    run("price_blocks.py", "--check")
    run("verify_revision.py")
    run("paired_design.py")
    run("check_ties.py")
    run("empirical_ties.py")
    run("empirical_replay.py")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true",
                        help="Recompute all tables, run all checks and regenerate figures.")
    parser.add_argument("--inputs", type=Path,
                        help="Writable UCI archive folder for --all. Defaults to inputs/ next to this file.")
    parser.add_argument("--plots", action="store_true",
                        help="Rebuild the figures after verification.")
    parser.add_argument("--stress", action="store_true",
                        help="Also solve 96 small formulation checks offline.")
    parser.add_argument("--synthetic", action="store_true",
                        help="Regenerate the original synthetic checks and scale examples.")
    args = parser.parse_args()
    if not __debug__ or os.environ.get("PYTHONOPTIMIZE") not in (None, "", "0"):
        parser.error("Use Python without -O or PYTHONOPTIMIZE. The checks require assertions.")
    if args.inputs and not args.all:
        parser.error("--inputs requires --all")
    if args.synthetic and not args.all:
        for name in ("robust_family.py","exact_binary.py","pool.py"):
            run(name)
    if args.all:
        rebuild((args.inputs or ROOT / "inputs").expanduser().resolve())
    verify()
    if args.stress or args.all:
        run("check_compact.py")
    if args.plots or args.all:
        (ROOT / "paper").mkdir(exist_ok=True)
        for script in sorted(STUDY.glob("plot*.py")):
            run(script.name)
    if args.all or args.synthetic:
        subprocess.run([sys.executable, "-B", "build_web.py"], cwd=ROOT, env=ENV, check=True)
    print("\nAll requested steps completed.")


if __name__ == "__main__":
    main()
