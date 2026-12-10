import json, os, re
from pathlib import Path
site=Path(os.environ.get('SITE_DIR','site'))
assert 'RESEARCH-SITE-3960-OK' in (site/'index.html').read_text(encoding='utf-8')
assert '<math ' in (site/'methodology/index.html').read_text(encoding='utf-8')
index=json.loads((site/'search/search_index.json').read_text(encoding='utf-8'))
assert any('калибров' in d['text'].lower() for d in index['docs'])
v=json.loads((site/'generated/version.json').read_text()); assert len(v['data_sha256'])==64
for page in site.rglob('*.html'):
    html=page.read_text(encoding='utf-8'); assert not re.search(r'<(?:script|link)\b[^>]*(?:src|href)=[\"\']https?://[^\"\']+\.(?:js|css)(?:[?\"\'])',html,re.I), page
print('PASS: control marker, native MathML, local search index, version, no external scripts/styles')
