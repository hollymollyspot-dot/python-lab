"""Local visual test (requires playwright and Chromium, not site runtime dependencies)."""
import functools, http.server, threading, json, os
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]; evidence=root/'evidence'; site=root/'site'
Handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root))
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler); threading.Thread(target=server.serve_forever,daemon=True).start(); base=f'http://127.0.0.1:{server.server_port}/site/'
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox']); context=browser.new_context(viewport={'width':1366,'height':900}); blocked=[]
    def route(r):
        if r.request.url.startswith(f'http://127.0.0.1:{server.server_port}/'): r.continue_()
        else: blocked.append(r.request.url); r.abort()
    context.route('**/*',route); page=context.new_page(); assert page.goto(base+'methodology/').status==200; page.locator('math').first.wait_for(); page.screenshot(path=str(evidence/'local-math.png'),full_page=True)
    assert page.locator('math').count()==2
    page.goto(base+'results/'); page.locator('img[src*="calibration.png"]').wait_for(); page.screenshot(path=str(evidence/'local-results.png'),full_page=True)
    page.goto(base); page.locator('label[for="__search"]').first.click(); page.locator('input[data-md-component="search-query"]').fill('калибровка'); page.wait_for_timeout(1600)
    hits=page.locator('.md-search-result__article').count(); assert hits>0,'Local Russian search returned no matches'; page.screenshot(path=str(evidence/'local-search.png'))
    # Render authentic captured local terminal output, not CI screenshots.
    for name in ['nox-build.log','failure-strict-link.log']:
        log=(evidence/name).read_text(); page.set_content('<html><body style="background:#15202b;color:#e5e7eb;padding:24px;font:18px monospace"><h2>Captured local command log (not GitHub Actions)</h2><pre></pre></body></html>'); page.locator('pre').evaluate('(el,log)=>el.textContent=log',log); page.screenshot(path=str(evidence/(name+'.png')),full_page=True)
    (evidence/'browser-check.json').write_text(json.dumps({'http_status':200,'math_count':2,'russian_search_hits':hits,'external_requests_blocked':blocked,'test':'localhost under /site/ with all external requests denied'},ensure_ascii=False,indent=2)); browser.close()
server.shutdown()
