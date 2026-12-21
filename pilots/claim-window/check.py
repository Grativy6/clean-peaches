"""Run the offline release checks. All fixtures and request text are synthetic."""
from pathlib import Path
import argparse
import os
import subprocess
import sys
import tempfile
import hashlib

ROOT=Path(__file__).resolve().parent
def run(*command):
    print('Checking',*(Path(c).name for c in command[:3]),flush=True)
    subprocess.run(command,cwd=ROOT,check=True,timeout=240)
def python(*args):
    run(sys.executable,'-B',*args)
def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--browser',action='store_true',help='Also use Playwright with local Chrome')
    flags=cli.parse_args()
    python('build.py','--check')
    python('recipient/check.py','--node')
    for name in ['meaning','domains','formulas','tolerance','candidate','runtime','divergence']:
        run('node','replay/'+name+'/test.cjs')
    for name in ['tolerance/example.py','candidate/cases.py','runtime/fixtures.py','divergence/instrument.py',
                 'divergence/audit.py','divergence/degrees.py','divergence/example.py']:
        python('replay/'+name)
    if flags.browser:
        for name in ['tolerance','candidate','runtime','divergence']:
            run('node','replay/'+name+'/browser.cjs')
        with tempfile.TemporaryDirectory(prefix='recipient-') as d:
            run('node','recipient/exchange.cjs',ROOT/'index.html',ROOT/'index.html',d)
            for sample in (ROOT/'recipient/example').glob('*.sha256'):
                p=Path(d)/sample.with_suffix('.json').name
                if hashlib.sha256(p.read_bytes()).hexdigest()!=sample.read_text().strip():
                    raise ValueError('Receipt did not reproduce '+p.name)
            print('Fresh sender and recipient reproduced all retained receipt bytes.')
    print('Claim Window checks passed.')
if __name__=='__main__':main()
