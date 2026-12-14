"""Live CDN/WASM integration; distinct from offline JS/TS smoke tests."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
from site_fixture import inline_page
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox']);page=b.new_page();page.set_content(inline_page(root/'website/studio/index.html'))
    def run(source,input=''):
        return page.evaluate('([source,input])=>FARunner.execute({language:"python",source,input},5000,new AbortController().signal)',[source,input])
    r=run('print(sum(map(int,input().split())))','2 3 -1\n');assert r['status']=='ok' and r['stdout']=='4\n',r
    r=run('import sys\nprint("α",end="")\nprint("debug",file=sys.stderr)');assert r['status']=='ok' and r['stdout']=='α' and r['stderr']=='debug\n',r
    print('PASS: Pyodide 0.27.7 real Python execution, stdin, Unicode and stderr');b.close()
