"""One-time preparation, deliberately NOT called by the site build."""
import argparse
import hashlib
from pathlib import Path
import pandas as pd

p=argparse.ArgumentParser(); p.add_argument('source',type=Path); p.add_argument('output',type=Path); a=p.parse_args()
raw=a.source.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='5d2fd9a414cf3fd6b74aa0dd7a800eb5acf3146884b52129257a4a741c9d41c3', 'Unexpected upstream file'
df=pd.read_csv(a.source)
s=df.SourceIP.str.startswith('192.168.'); d=df.DestinationIP.str.startswith('192.168.')
assert (s ^ d).all(), 'Exactly one internal host required'
host=df.SourceIP.where(s,df.DestinationIP)
# Anonymous labels retain grouping only; not used by model.
groups={v:f'host-{i:02}' for i,v in enumerate(sorted(host.unique()))}
df.insert(0,'Group',host.map(groups)); df=df.drop(columns=['SourceIP','DestinationIP','SourcePort','DestinationPort','TimeStamp'])
if a.output.exists(): raise FileExistsError(a.output)
df.to_csv(a.output,index=False)
