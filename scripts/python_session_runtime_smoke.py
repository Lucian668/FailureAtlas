"""Live Pyodide integration. Requires CDN access; not the offline transport fixture."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
from site_fixture import inline_page
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox']);page=b.new_page();page.set_content(inline_page(ROOT/'website/studio/index.html'))
    page.evaluate('window.testKernel=FAPythonSession.create()')
    def run(source,input='',timeout=5000):
        return page.evaluate('([source,input,timeout])=>testKernel.run({source,input},timeout)',[source,input,timeout])
    r=run('import csv, io\nrows=list(csv.DictReader(io.StringIO(fa_asset_text)))\nerrors=[abs(float(row["prediction"])-float(row["truth"])) for row in rows]', 'truth,prediction\n1,4\n2,3\n');assert r['status']=='ok',r
    r=run('print(sum(errors)/len(errors))\nprint(repr(fa_asset_text))');assert r['status']=='ok' and r['stdout']=="2.0\n''\n",r
    assert page.evaluate('testKernel.info().completed')==2
    r=run('import sys\nprint(input())\nprint("α",file=sys.stderr)','hello\n');assert r['status']=='ok' and r['stdout']=='hello\n' and r['stderr']=='α\n',r
    page.evaluate('testKernel.reset()');r=run('print(errors)');assert r['status']=='runtime' and 'NameError' in r['error'],r
    r=run('while True: pass',timeout=250);assert r['status']=='timeout',r
    r=run('print("recovered")');assert r['status']=='ok' and r['stdout']=='recovered\n',r
    page.evaluate('testKernel.reset()');b.close();print('PASS: real Pyodide shared globals, CSV, stdin, stderr, reset, timeout and recovery')
