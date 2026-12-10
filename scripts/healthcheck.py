import json, os, sys, time, urllib.request
base=sys.argv[1].rstrip('/')+'/'
expected_commit=sys.argv[2]; expected_data=sys.argv[3]
for attempt in range(12):
    try:
        nonce=f'?v={expected_commit}&attempt={attempt}'
        with urllib.request.urlopen(base+nonce,timeout=15) as r:
            assert r.status==200 and b'RESEARCH-SITE-3960-OK' in r.read()
        with urllib.request.urlopen(base+'generated/version.json'+nonce,timeout=15) as r:
            v=json.load(r); assert r.status==200 and v['commit']==expected_commit and v['data_sha256']==expected_data, f'Unexpected published version: {v}'
        with urllib.request.urlopen(base+'methodology/'+nonce,timeout=15) as r: assert b'<math ' in r.read()
        with urllib.request.urlopen(base+'search/search_index.json'+nonce,timeout=15) as r: assert len(json.load(r)['docs'])>0
        print(f'PASS HTTP 200, marker, commit {expected_commit}, data {expected_data}, MathML and search index: {base}'); sys.exit(0)
    except Exception as e:
        print(f'Attempt {attempt+1}: {type(e).__name__}: {e}',flush=True); time.sleep(5)
raise SystemExit('Healthcheck failed')
