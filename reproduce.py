"""Verify the bundled benchmarks or reproduce the complete MIPST-KNOW study."""
from pathlib import Path
import subprocess,sys,os,argparse
p=Path(__file__).resolve().parent
cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument('--synthetic',action='store_true',help='Also rerun all mathematical and synthetic checks')
cli.add_argument('--all',action='store_true',help='Also download the verified UCI inputs and run the four applications')
cli.add_argument('--inputs',type=Path,default=p/'inputs')
a=cli.parse_args()
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1',MPLBACKEND='Agg',PYTHONDONTWRITEBYTECODE='1')
def call(s,*args):
    print(s,flush=True)
    subprocess.run([sys.executable,s+'.py',*args],cwd=p/'study',check=True)
if a.synthetic or a.all:
    for s in ('robust_family','exact_binary','pool'):
        call(s)
if a.all:
    call('prepare',str(a.inputs.resolve()))
    call('benchmark',str(a.inputs.resolve()))
    call('transfer_check',str(a.inputs.resolve()))
    call('plot')
    subprocess.run([sys.executable,'build_web.py'],cwd=p,check=True)
call('verify')
