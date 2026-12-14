"""Exercise the real iframe/Worker/session channel with a tiny fake Pyodide API.
This is a transport/UI test, not evidence of real Python execution.
"""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from site_fixture import inline_page
ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.environ.get('SCREENSHOT_DIR','/mnt/data/stage21'));OUT.mkdir(parents=True,exist_ok=True)
html=inline_page(ROOT/'website/studio/index.html').replace('<head>','<head><base href="https://failureatlas.test/studio/"><script>const memory=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>memory.get(k)??null,setItem:(k,v)=>memory.set(k,String(v))}});</script>',1)
needle="importScripts(base+'pyodide.js');py=await self.loadPyodide({indexURL:base});"
mock="""const vars=new Map(),encode=new TextEncoder();let out;py={globals:{set:(k,v)=>vars.set(k,v)},setStdout:o=>out=o.write,setStderr:()=>{},runPythonAsync:async s=>{if(s.startsWith('import sys as __fa_sys'))return;if(s==='x = 42'){vars.set('x',42);return;}if(s==='print(x)'){if(!vars.has('x'))throw Error('NameError: x');out(encode.encode(String(vars.get('x'))+'\\n'));return;}if(s==='print(fa_asset_text)'){out(encode.encode(vars.get('fa_asset_text')+'\\n'));return;}if(s==='while True: pass')await new Promise(()=>{});throw Error('unsupported test source');}};"""
assert html.count(needle)==1
html=html.replace(needle,mock)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html)
    page.locator('#language').select_option('zh');page.locator('nav a[href="#projects"]').click();page.locator('#project-name').fill('Python session transport test');page.locator('#project-form button').click();page.locator('nav a[href="#notebook"]').click();page.locator('#nb-kernel-enabled').check()
    for source in ['x = 42','print(x)']:
        page.locator('#nb-add button').nth(2).click();c=page.locator('.nb-cell[data-kind="code"]').last;c.locator('textarea').fill(source);c.locator('select').last.select_option('python');c.get_by_text('运行单元',exact=True).click();expect(c.locator('pre').first).to_be_visible(timeout=12000)
    expect(page.locator('.nb-cell[data-kind="code"]').last.locator('pre')).to_have_text('42\n');expect(page.locator('#nb-kernel-count')).to_contain_text('2');expect(page.locator('#nb-kernel-state')).to_have_text('会话就绪')
    expect(page.locator('#nb-audit [data-state="observed"] strong')).to_have_text('2')
    first=page.locator('.nb-cell[data-kind="code"]').first
    first.locator('textarea').fill('x = 43')
    expect(page.locator('#nb-kernel-count')).to_contain_text('0')
    expect(page.locator('[data-nb-observation]')).to_have_count(0)
    expect(page.locator('#nb-audit [data-state="pending"] strong')).to_have_text('2')
    first.locator('textarea').fill('x = 42')
    for c in page.locator('.nb-cell[data-kind="code"]').all():
        c.get_by_text('运行单元',exact=True).click()
        expect(c.locator('pre').first).to_be_visible(timeout=12000)
    expect(page.locator('#nb-audit [data-state="observed"] strong')).to_have_text('2')
    # A fresh batch must reproduce the same two observations without relying on existing globals.
    page.locator('#nb-run-all').click()
    expect(page.locator('#nb-run-progress')).to_contain_text('2 / 2 · 已完成',timeout=20000)
    expect(page.locator('#nb-kernel-count')).to_contain_text('2')
    expect(page.locator('.nb-cell[data-kind="code"]').last.locator('pre')).to_have_text('42\n')
    expect(page.locator('#nb-export-run')).to_be_enabled()
    with page.expect_download() as downloaded:
        page.locator('#nb-export-run').click()
    import json
    record=json.loads(downloaded.value.path().read_text())
    assert record['schema']=='fa-notebook-run-1' and record['status']=='completed'
    assert [s['source'] for s in record['plan']['steps']]==['x = 42','print(x)']
    assert record['entries'][1]['observation']['stdout']=='42\n' and not record['verified']
    first.locator('textarea').fill('unsupported')
    page.locator('#nb-run-all').click()
    expect(page.locator('#nb-run-progress')).to_contain_text('0 / 2 · 遇错停止',timeout=20000)
    expect(page.locator('#nb-pipeline [data-status="not-run"]')).to_have_count(1)
    expect(page.locator('.nb-cell[data-kind="code"]').last.locator('pre')).to_have_count(0)
    first.locator('textarea').fill('while True: pass')
    page.locator('#nb-run-all').click()
    expect(page.locator('#nb-kernel-state')).to_have_text('正在计算…',timeout=12000)
    page.locator('#nb-stop-all').click()
    expect(page.locator('#nb-run-progress')).to_contain_text('0 / 2 · 已取消',timeout=12000)
    expect(page.locator('#nb-pipeline [data-status="cancelled"]')).to_have_count(1)
    first.locator('textarea').fill('x = 42')
    page.locator('#nb-run-all').click()
    expect(page.locator('#nb-run-progress')).to_contain_text('2 / 2 · 已完成',timeout=20000)
    # Snapshot stores observations, not the live environment.
    page.locator('#nb-title').fill('会话控制测试（模拟运行时）');page.locator('#nb-save').click();page.locator('#nb-kernel-reset').click();expect(page.locator('#nb-kernel-count')).to_contain_text('0');page.locator('.nb-cell[data-kind="code"]').last.get_by_text('运行单元',exact=True).click();expect(page.locator('.nb-cell[data-kind="code"]').last.locator('pre')).to_contain_text('NameError: x',timeout=12000)
    expect(page.locator('#nb-kernel-state')).to_have_text('尚未启动')
    first=page.locator('.nb-cell[data-kind="code"]').first;first.locator('textarea').fill('while True: pass');first.get_by_text('运行单元',exact=True).click();expect(page.locator('#nb-kernel-state')).to_have_text('正在计算…',timeout=12000);first.get_by_text('停止',exact=True).click();expect(page.locator('#nb-kernel-state')).to_have_text('尚未启动')
    first.locator('textarea').fill('x = 42');first.get_by_text('运行单元',exact=True).click();expect(page.locator('#nb-kernel-count')).to_contain_text('1',timeout=12000)
    page.locator('nav a[href="#projects"]').click();page.locator('#project-name').fill('Other project');page.locator('#project-form button').click();page.locator('nav a[href="#notebook"]').click();expect(page.locator('#nb-kernel-enabled')).not_to_be_checked();expect(page.locator('#nb-kernel-count')).to_contain_text('0');page.locator('#active-project').select_option(index=1);expect(page.locator('#nb-kernel-enabled')).not_to_be_checked();expect(page.locator('#nb-kernel-count')).to_contain_text('0')
    page.locator('#language').select_option('en');expect(page.locator('#nb-kernel-state')).to_have_text('Not started');page.set_viewport_size({'width':390,'height':844});page.locator('#language').select_option('zh');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.screenshot(path=str(OUT/'kernel-mobile-transport-test.png'),full_page=True);assert not errors,errors;b.close()
    print('PASS: real Worker transport, simulated runtime, reuse, reset, stop, project isolation, bilingual mobile')
