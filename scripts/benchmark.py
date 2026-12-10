"""Measured cold/warm runs and controlled input change (temporary copy only)."""
import csv, json, shutil, tempfile, time
from pathlib import Path
import pandas as pd
from run_experiment import ROOT,DATA,run,sha,valid

def main():
    start_data=sha(DATA); records=[]
    with tempfile.TemporaryDirectory(dir=ROOT/'.work') as tmp:
        cache=Path(tmp)/'cache'; changed=Path(tmp)/'changed.csv'
        def measure(label,data=DATA,force=False):
            t=time.perf_counter(); folder=run(data,cache,force); dt=time.perf_counter()-t
            records.append({'case':label,'seconds':dt,'key':folder.name,'metrics_sha256':sha(folder/'metrics.csv')}); return folder
        for i in range(3):
            base=measure(f'cold-{i+1}',force=True); measure(f'warm-{i+1}')
        # Remove every 10th row deterministically; do not relabel or touch original.
        df=pd.read_csv(DATA); df.loc[df.index%10!=0].to_csv(changed,index=False)
        different=measure('changed-data',changed); assert base.name!=different.name and sha(base/'metrics.csv')!=sha(different/'metrics.csv') and sha(base/'calibration.png')!=sha(different/'calibration.png')
        measure('changed-warm',changed)
        (base/'calibration.png').write_bytes(b'controlled corruption'); assert not valid(base,base.name)
        measure('corrupt-cache-recovery'); assert valid(base,base.name)
        assert sha(DATA)==start_data
    with (ROOT/'evidence/benchmark.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=records[0]); w.writeheader(); w.writerows(records)
    print('PASS: changed data produces new metrics/plot; cache corruption detected; source unchanged')
if __name__=='__main__':
    (ROOT/'.work').mkdir(exist_ok=True); main()
