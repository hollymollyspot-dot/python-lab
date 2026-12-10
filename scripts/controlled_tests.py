"""Reproducible negative checks; no tracked inputs modified."""
import os, subprocess, sys, tempfile
from pathlib import Path
import pandas as pd
from run_experiment import ROOT,DATA,sha

def execute(name,command,env=None):
    p=subprocess.run(command,cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
    log=f'CONTROLLED TEST: {name}\nExit code: {p.returncode}\n\n'+p.stdout
    (ROOT/'evidence'/f'failure-{name}.log').write_text(log,encoding='utf-8')
    assert p.returncode!=0, f'Expected failure: {name}'
    print(name,'expected failure',p.returncode)

def main():
    before=sha(DATA)
    with tempfile.TemporaryDirectory(dir=ROOT/'.work') as tmp:
        t=Path(tmp); df=pd.read_csv(DATA); bad=t/'invalid.csv'; df.loc[0,'Label']='Unexpected'; df.to_csv(bad,index=False)
        execute('invalid-label',[sys.executable,'scripts/run_experiment.py','--data',str(bad),'--cache',str(t/'cache')]); df=pd.read_csv(DATA); df=df.drop(columns=['Duration']); df.to_csv(bad,index=False)
        execute('missing-feature',[sys.executable,'scripts/run_experiment.py','--data',str(bad),'--cache',str(t/'cache')]); env=os.environ.copy(); env.update(NEGATIVE_TEST='1',SITE_DIR=str(t/'site'))
        execute('strict-link',[sys.executable,'scripts/build_site.py'],env)
    subprocess.run([sys.executable,'scripts/build_site.py'],cwd=ROOT,check=True)
    subprocess.run([sys.executable,'scripts/audit_site.py'],cwd=ROOT,check=True)
    assert sha(DATA)==before
if __name__=='__main__': main()
