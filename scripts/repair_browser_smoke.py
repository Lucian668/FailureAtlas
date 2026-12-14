"""Real Chromium repair workflow (offline inlined assets)."""
import json, os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from site_fixture import inline_page
ROOT=Path(__file__).resolve().parents[1];DEST=Path(os.environ.get('SCREENSHOT_DIR','/mnt/data/stage16'));DEST.mkdir(parents=True,exist_ok=True)
html=inline_page(ROOT/'website/studio/index.html').replace('<head>','<head><base href="https://failureatlas.test/studio/"><script>const memory=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>memory.get(k)??null,setItem:(k,v)=>memory.set(k,String(v))}});</script>',1)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox']);page=browser.new_page(viewport={'width':1440,'height':1000},accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(html);page.locator('#language').select_option('zh');page.locator('nav a[href="#projects"]').click();page.locator('#project-name').fill('模型可靠修复');page.locator('#project-form button').click()
    page.keyboard.press('Control+k');page.locator('#command-query').fill('失效修复');page.locator('#command-items button').click();expect(page.locator('#repair')).to_be_visible();expect(page.locator('#repair-verdict')).to_contain_text('可行修复');assert page.locator('#repair-formula math').count()==1
    page.locator('#repair-map [tabindex]').focus();page.keyboard.press('ArrowRight');expect(page.locator('#repair-cell')).to_contain_text('目标');page.locator('#repair-history button').first.click();expect(page.locator('#repair-history-detail')).to_contain_text('下界')
    page.locator('#repair-history button').last.click();page.evaluate('scrollTo(0,0)');page.screenshot(path=str(DEST/'repair-zh.png'));page.locator('#repair-plan').scroll_into_view_if_needed();page.screenshot(path=str(DEST/'repair-plan-zh.png'))
    with page.expect_download() as dl:page.locator('#repair-export').click()
    r=json.loads(Path(dl.value.path()).read_text());assert r['upper'] is not None and r['lower']<=r['upper'];(DEST/'repair-evidence.json').write_text(json.dumps(r,indent=2))
    page.locator('#repair-archive').click();page.locator('nav a[href="#projects"]').click();expect(page.locator('#artifact-list')).to_contain_text('修复证据');page.locator('#artifact-list').get_by_text('打开失效修复').click();expect(page.locator('#repair-verdict')).to_contain_text('可行修复')
    for e in page.locator('#repair-variables input[type=checkbox]').all():e.check()
    expect(page.locator('#repair-export')).to_be_disabled();page.locator('#repair-run').click();expect(page.locator('#repair-verdict')).to_have_text('已认证不可行');page.locator('#repair-demo').click()
    page.locator('#repair-file').set_input_files({'name':'model.json','mimeType':'application/json','buffer':json.dumps(r['proposal']['model']).encode()});expect(page.locator('#repair-variables input[type=number]').first).to_have_value('64')
    page.locator('#repair-demo').click();page.locator('#language').select_option('en');expect(page.locator('#repair h1')).to_have_text('Find the least costly repair');page.evaluate('scrollTo(0,0)');page.screenshot(path=str(DEST/'repair-en.png'))
    page.set_viewport_size({'width':390,'height':844});page.locator('#language').select_option('zh');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.screenshot(path=str(DEST/'repair-mobile.png'),full_page=True)
    assert not errors,errors;browser.close();print('PASS: repair inputs, certified result, interactive chart, export, project replay, locked infeasibility, bilingual mobile')
