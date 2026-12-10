import csv, os, subprocess, tempfile, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
# Run with already installed Nox environment; no network or dependency installation.
rows=[]
for i in range(3):
    with tempfile.TemporaryDirectory(dir=ROOT/'.work') as tmp:
        env=os.environ.copy(); env['EXPERIMENT_CACHE_DIR']=str(Path(tmp)/'cache'); env['SITE_DIR']=str(Path(tmp)/'site')
        for mode in ['cold','warm']:
            t=time.perf_counter(); p=subprocess.run(['nox','-s','build','--no-install'],cwd=ROOT,env=env,capture_output=True,text=True); elapsed=time.perf_counter()-t
            if p.returncode: raise RuntimeError(p.stdout+p.stderr)
            site=Path(env['SITE_DIR']); rows.append({'run':i+1,'mode':mode,'seconds':elapsed,'site_bytes':sum(f.stat().st_size for f in site.rglob('*') if f.is_file()),'index_bytes':(site/'index.html').stat().st_size}); (ROOT/'evidence'/f'build-{mode}-{i+1}.log').write_text(p.stdout+p.stderr,encoding='utf-8')
with (ROOT/'evidence/build-times.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=rows[0]); w.writeheader(); w.writerows(rows)
