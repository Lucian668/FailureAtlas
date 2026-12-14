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
            assert not errors,errors;browser.close();print('PASS: HTTP root redirect, subpath, legacy deep link, embedded navigation, preserved state, persistent storage and actual TS asset fetch')
    finally:
        server.shutdown();server.server_close()
