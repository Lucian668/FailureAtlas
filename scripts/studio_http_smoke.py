"""Actual HTTP/subpath route and cross-page state checks (requires browser navigation)."""
import contextlib, functools, os, tempfile, threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
with tempfile.TemporaryDirectory() as tmp:
    (Path(tmp)/'FailureAtlas').symlink_to(ROOT/'website',target_is_directory=True)
    server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=tmp));thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    base=f'http://127.0.0.1:{server.server_port}/FailureAtlas/'
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox']);page=browser.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(base);expect(page.locator('#overview')).to_be_visible();assert '/studio/' in page.url
            page.locator('#language').select_option('zh');page.locator('nav a[href="#certify"]').click();f=page.frame_locator('iframe[title="Model certification"]');expect(f.locator('h1')).to_have_text('失效认证工作台');expect(f.locator('header')).to_be_hidden();f.locator('#budget').fill('2049')
            page.locator('nav a[href="#code"]').click();page.locator('#source').fill('print(123)');page.locator('#save').click();page.locator('nav a[href="#certify"]').click();expect(f.locator('#budget')).to_have_value('2049')
            page.locator('#language').select_option('en');expect(f.locator('h1')).to_have_text('Certificate Studio');page.locator('nav a[href="#code"]').click();expect(page.locator('#source')).to_have_value('print(123)');page.reload();page.locator('#restore').click();expect(page.locator('#source')).to_have_value('print(123)')
            page.goto(base+'index.html?experiment=FA-NUM-0001#lab');expect(page.locator('#experiment-id')).to_have_text('FA-NUM-0001');assert '/studio/' not in page.url
            page.goto(base+'studio/#code');page.locator('#code-language').select_option('typescript');page.locator('#example').click();page.locator('#run').click();expect(page.locator('#run')).to_be_enabled(timeout=45000);assert page.locator('#result-rows').inner_text().count('WRONG')==2
            page.locator('nav a[href="#projects"]').click();page.locator('#project-name').fill('HTTP persistence check');page.locator('#project-form button').click();expect(page.locator('#project-title')).to_have_text('HTTP persistence check');page.locator('nav a[href="#code"]').click();page.locator('#project-save-suite').click();page.locator('nav a[href="#projects"]').click();expect(page.locator('#artifact-list .artifact-row')).to_have_count(1);page.reload();expect(page.locator('#project-title')).to_have_text('HTTP persistence check');expect(page.locator('#artifact-list .artifact-row')).to_have_count(1)
            # Real HTTP origin, real localStorage, and two explicit JS runs. Fixture is synthetic.
            page.locator('nav a[href="#notebook"]').click()
            page.locator('#nb-title').fill('Persistence regression fixture')
            page.locator('#nb-add button').nth(2).click()
            source=page.locator('.nb-cell[data-kind="code"] textarea')
            source.fill('print(JSON.stringify({metric:10,label:"baseline"}))')
            page.locator('#nb-run-all').click()
            expect(page.locator('#nb-run-progress')).to_contain_text('1 / 1',timeout=20000)
            expect(page.locator('#nb-run-all')).to_be_enabled(timeout=20000)
            source.fill('print(JSON.stringify({metric:20,label:"candidate"}))')
            page.locator('#nb-run-all').click()
            expect(page.locator('#nb-run-all')).to_be_enabled(timeout=20000)
            runs=page.evaluate("JSON.parse(localStorage.getItem('failureatlas.projects.v1')).projects[0].items.filter(a=>a.kind==='notebook-run')")
            assert len(runs)==2 and '"metric":20' in runs[0]['data']['entries'][0]['observation']['stdout']
            assert '"metric":10' in runs[1]['data']['entries'][0]['observation']['stdout']
            page.reload()
            expect(page.locator('#nb-run-baseline')).to_be_visible()
            page.locator('nav a[href="#projects"]').click()
            for run,expected in [(runs[0],'"metric":20'),(runs[1],'"metric":10')]:
                # Same-second names can coincide; open by persisted ID using the history selector.
                page.locator('nav a[href="#notebook"]').click()
                page.locator('#nb-inspect-run').select_option(run['id'])
                expect(page.locator('#nb-run-inspection')).to_contain_text(expected)
                page.locator('nav a[href="#projects"]').click()
            page.locator('nav a[href="#notebook"]').click()
            if page.locator('#nb-run-baseline').input_value()!=runs[1]['id']:
                page.get_by_text('Swap baseline and candidate',exact=True).click()
            expect(page.locator('#nb-run-baseline')).to_have_value(runs[1]['id'])
            expect(page.locator('#nb-run-candidate')).to_have_value(runs[0]['id'])
            expect(page.locator('.nb-history-metric[data-category="configuration"] strong')).to_have_text('1')
            with page.expect_download() as dl:
                page.locator('#nb-export-comparison').click()
            import json
            comparison=json.loads(Path(dl.value.path()).read_text())
            assert comparison['rows'][0]['outputChanged'] is True and comparison['rows'][0]['changes']==['source']
            assert comparison['rows'][0]['numericPairs']==[{'key':'metric','before':10,'after':20,'delta':10}]
            assert not errors,errors;browser.close();print('PASS: HTTP routes, embedded navigation, persistent draft and projects, actual TS asset fetch')
    finally:
        server.shutdown();server.server_close()
