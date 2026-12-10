"""Controlled P3 input variant, not additional scientific evidence; never overwrites files."""
import argparse
from pathlib import Path
import pandas as pd
from run_experiment import DATA
p=argparse.ArgumentParser(); p.add_argument('output',type=Path); args=p.parse_args()
if args.output.exists(): raise FileExistsError(args.output)
df=pd.read_csv(DATA); args.output.parent.mkdir(parents=True,exist_ok=True)
df.loc[df.index%10!=0].to_csv(args.output,index=False)
print(f'Controlled variant: {len(df)} -> {len(df.loc[df.index%10!=0])} rows; label values unchanged')
