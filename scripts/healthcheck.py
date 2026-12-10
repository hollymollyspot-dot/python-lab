"""Verify live HTTP content, optionally using the existing authenticated SSH host as transport."""
import argparse
import json
import shlex
import subprocess
import time
import urllib.request

p=argparse.ArgumentParser()
p.add_argument('url'); p.add_argument('commit'); p.add_argument('data_sha')
p.add_argument('--ssh-host'); p.add_argument('--ssh-port'); p.add_argument('--ssh-key'); p.add_argument('--known-hosts')
a=p.parse_args(); base=a.url.rstrip('/')+'/'


def fetch(url):
    if not a.ssh_host:
        with urllib.request.urlopen(url,timeout=15) as r:
            return r.status,r.read()
    # GitHub-hosted direct HTTPS to Helios timed out. Ask Helios to make an HTTP
    # request to its PUBLIC URL; do not read files from disk or skip HTTP status.
    # curl or Python stdlib returns response bytes followed by a status line.
    curl=shlex.join(['curl','-sS','-L','--connect-timeout','8','--max-time','20','-w',r'\n%{http_code}',url])
    py='import sys,urllib.request; r=urllib.request.urlopen(sys.argv[1],timeout=18); sys.stdout.buffer.write(r.read()+b"\\n"+str(r.status).encode())'
    python=shlex.join(['python3','-c',py,url])
    command='sh -c '+shlex.quote(f'if command -v curl >/dev/null 2>&1; then exec {curl}; else exec {python}; fi')
    ssh=['ssh','-i',a.ssh_key,'-o','IdentitiesOnly=yes','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o',f'UserKnownHostsFile={a.known_hosts}','-o','ConnectTimeout=20','-p',a.ssh_port,a.ssh_host,command]
    result=subprocess.run(ssh,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=45,check=True)
    body,status=result.stdout.rsplit(b'\n',1)
    return int(status.strip()),body


for attempt in range(5 if a.ssh_host else 12):
    try:
        nonce=f'?v={a.commit}&attempt={attempt}'
        status,body=fetch(base+nonce); assert status==200 and b'RESEARCH-SITE-3960-OK' in body
        status,body=fetch(base+'generated/version.json'+nonce); v=json.loads(body)
        assert status==200 and v['commit']==a.commit and v['data_sha256']==a.data_sha, f'Unexpected published version: {v}'
        status,body=fetch(base+'methodology/'+nonce); assert status==200 and b'<math ' in body
        status,body=fetch(base+'search/search_index.json'+nonce); assert status==200 and len(json.loads(body)['docs'])>0
        print(f'PASS HTTP 200, marker, commit {a.commit}, data {a.data_sha}, MathML and search index; transport: '+('Helios SSH → public HTTP' if a.ssh_host else 'direct HTTP'))
        raise SystemExit(0)
    except Exception as e:
        print(f'Attempt {attempt+1}: {type(e).__name__}: {e}',flush=True); time.sleep(5)
raise SystemExit('Healthcheck failed')
