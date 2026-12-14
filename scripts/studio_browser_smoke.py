"""Real browser execution of user snippets in opaque-origin workers; no server execution."""
import json, os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from site_fixture import inline_page
ROOT=Path(__file__).resolve().parents[1];DEST=Path(os.environ.get('SCREENSHOT_DIR','/mnt/data/stage13'));DEST.mkdir(parents=True,exist_ok=True)
html=inline_page(ROOT/'website/studio/index.html')
html=html.replace('<head>','<head><base href="https://failureatlas.test/studio/"><script>const memory=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>memory.get(k)??null,setItem:(k,v)=>memory.set(k,String(v))}});</script>',1)
compiler=ROOT/'website/assets/runtime/typescript.js'
if not compiler.exists(): raise RuntimeError('Build TypeScript runtime first: npm run runtime:build')
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':1000},accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(html)
    # Inject a same-file fetch fixture for the real local compiler; no substitute implementation.
    page.evaluate('(compiler)=>{const native=window.fetch.bind(window);window.fetch=(url,...args)=>String(url).endsWith("/assets/runtime/typescript.js")?Promise.resolve({ok:true,text:()=>Promise.resolve(compiler)}):native(url,...args);}',compiler.read_text())
    page.locator('#language').select_option('zh');page.screenshot(path=str(DEST/'studio-overview-zh.png'))
    page.keyboard.press('Control+k');expect(page.locator('#command')).to_be_visible();page.locator('#command-query').fill('代码测试');page.locator('#command-items button').click();expect(page.locator('#code')).to_be_visible()
    page.locator('#run').click();expect(page.locator('#run')).to_be_enabled(timeout=15000);expect(page.locator('#result-rows')).to_contain_text('错误答案');assert page.locator('#result-rows tr').count()==4
    with page.expect_download() as dl:page.locator('#report-export').click()
    report=json.loads(Path(dl.value.path()).read_text());assert [r['verdict'] for r in report['results']]==['pass','wrong','pass','wrong'];assert report['complete'] and report['results'][1]['stdout']=='5\n'
    (DEST/'example-judge-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    page.evaluate('scrollTo(0,0)');page.screenshot(path=str(DEST/'studio-code-zh.png'))
    page.locator('#result-metrics').scroll_into_view_if_needed();page.screenshot(path=str(DEST/'studio-results-zh.png'))
    page.locator('#duration-chart rect[role=button]').nth(3).click();expect(page.locator('#detail-expected')).to_have_text('-10\n');assert page.locator('#mismatch').is_visible()
    page.locator('#failures').click();assert page.locator('#case-tabs button').count()==2
    page.locator('#source-file').set_input_files({'name':'solution.js','mimeType':'text/javascript','buffer':b'const n=Number(readLine());print(readLine().trim().split(/\\s+/).map(Number).slice(0,n).reduce((a,b)=>a+b,0));'}) # upload handler is asynchronous
    page.wait_for_function('document.querySelector("#source").value.includes("reduce((a,b)")')
    page.locator('#run').click();expect(page.locator('#run')).to_be_enabled(timeout=15000);assert page.locator('#result-rows').inner_text().count('通过')==2
    page.locator('#example').click();page.locator('#judge-mode').select_option('reference');page.locator('#gen-toggle').click();page.locator('#gen-count').fill('4');page.locator('#generate').click();page.locator('#run').click();expect(page.locator('#run')).to_be_enabled(timeout=15000);assert page.locator('#result-rows').inner_text().count('错误答案')>=1
    page.locator('#code-language').select_option('typescript');page.locator('#example').click();page.locator('#run').click();expect(page.locator('#run')).to_be_enabled(timeout=30000);assert page.locator('#result-rows').inner_text().count('错误答案')==2, page.locator('#result-rows').inner_text()
    # Direct worker contract tests: actual output, timeout, network isolation, untrusted postMessage ignored.
    def execute(code,timeout=600,language='javascript'):
        return page.evaluate('([source,timeout,language])=>FARunner.execute({source,input:"",language},timeout,new AbortController().signal)',[code,timeout,language])
    assert execute('print(2+3)')['stdout']=='5\n'
    assert execute('let = ;')['status']=='compile'
    assert execute('throw new Error("boom")')['status']=='runtime'
    assert execute('while(true){}')['status']=='timeout'
    assert execute('print("x".repeat(70000))')['status']=='output-limit'
    assert execute('self.postMessage({kind:"result",status:"ok",stdout:"forged"}); print("actual");')['stdout']=='actual\n'
    isolation=execute('print(self.location.origin);try{await fetch("https://example.com/");print("network allowed")}catch(e){print("blocked")}');assert isolation['stdout']=='null\nblocked\n',isolation
    cancel=page.evaluate('async()=>{const a=new AbortController();setTimeout(()=>a.abort(),100);return FARunner.execute({language:"javascript",source:"while(true){}",input:""},5000,a.signal)}');assert cancel['status']=='cancelled'
    # Real TS compiler syntax error classification, not type checking.
    assert execute('const n: number = 2; print(n+1);',2000,'typescript')['stdout']=='3\n'
    assert execute('const n: = ;',2000,'typescript')['status']=='compile'
    page.locator('#code-language').select_option('javascript');page.locator('#example').click();page.locator('#input-file').set_input_files({'name':'input.txt','mimeType':'text/plain','buffer':b'2\n5 6\n'});expect(page.locator('#case-input')).to_have_value('2\n5 6\n');page.locator('#expected-file').set_input_files({'name':'expected.txt','mimeType':'text/plain','buffer':b'11\n'});expect(page.locator('#case-expected')).to_have_value('11\n')
    page.locator('#save').click();page.locator('#source').fill('print(0)');page.locator('#restore').click();assert 'filter' in page.locator('#source').input_value()
    page.locator('#language').select_option('en');expect(page.locator('#code h1')).to_have_text('Code testing laboratory');page.evaluate('scrollTo(0,0)');page.screenshot(path=str(DEST/'studio-code-en.png'))
    page.set_viewport_size({'width':390,'height':844});page.locator('#language').select_option('zh');page.evaluate('scrollTo(0,0)');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.screenshot(path=str(DEST/'studio-mobile.png'),full_page=True)
    if os.environ.get('FA_TEST_PYTHON')=='1':
        py=execute('a = [1, 2, 3]\nprint(sum(a))',5000,'python');assert py['status']=='ok' and py['stdout']=='6\n',py
        py=page.evaluate('()=>FARunner.execute({language:"python",source:"print(sum(map(int,input().split())))",input:"2 3 -1\\n"},5000,new AbortController().signal)');assert py['status']=='ok' and py['stdout']=='4\n',py
        print('PASS: real Pyodide Python execution and stdin')
    assert not errors,errors;browser.close();print('PASS: actual JS/TS execution, judge, differential stress cases, upload, timeout, cancel, output limit, opaque origin/network denial, message isolation, exports, bilingual mobile')
