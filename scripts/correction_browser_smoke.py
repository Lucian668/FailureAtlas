"""Chromium offline fixture: explicit partitions, freeze/reveal, linked evidence and archive."""
import json, os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from site_fixture import inline_page
ROOT=Path(__file__).resolve().parents[1]
DEST=Path(os.environ.get('SCREENSHOT_DIR','/tmp/failureatlas-ui'));DEST.mkdir(parents=True,exist_ok=True)
html=inline_page(ROOT/'website/studio/index.html').replace('<head>','<head><base href="https://failureatlas.test/studio/"><script>const memory=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>memory.get(k)??null,setItem:(k,v)=>memory.set(k,String(v))}});</script>',1)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox']);page=browser.new_page(viewport={'width':1440,'height':1000},accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(html);page.locator('#language').select_option('zh');page.locator('nav a[href="#projects"]').click();page.locator('#project-name').fill('预测修复测试');page.locator('#project-form button').click()
    page.locator('nav a[href="#data"]').click();page.locator('#data [data-route="correction"]').click();expect(page.locator('#correction')).to_be_visible();page.locator('#correction-demo').click();expect(page.locator('#correction-evaluate')).to_be_disabled();page.locator('#correction-freeze').click();expect(page.locator('#correction-rule')).to_have_text('region = south ∧ temperature > 21');expect(page.locator('#correction-result')).to_be_hidden();expect(page.locator('#correction-cap')).to_be_disabled();page.screenshot(path=str(DEST/'correction-plan-zh.png'))
    page.locator('#correction-edit').click();expect(page.locator('#correction-cap')).to_be_enabled();page.locator('#correction-freeze').click();page.locator('#correction-evaluate').click();expect(page.locator('#correction-result')).to_be_visible();assert page.locator('#correction-metrics strong').all_text_contents()==['4.2708','2.8625','1.4083','12'];expect(page.locator('#correction-edit')).to_be_disabled();expect(page.locator('#correction-freeze')).to_be_disabled();page.evaluate('scrollTo(0,0)');page.screenshot(path=str(DEST/'correction-zh.png'))
    page.locator('#correction-filter').select_option('worse');expect(page.locator('#correction-page')).to_contain_text('12');assert page.locator('#correction-rows tr').count()==12;page.locator('#correction-rows button').nth(1).click();expect(page.locator('#correction-rows tr').nth(1)).to_have_attribute('aria-selected','true');page.locator('#correction-filter').scroll_into_view_if_needed();page.screenshot(path=str(DEST/'correction-side-effects-zh.png'))
    with page.expect_download() as d:page.locator('#correction-export').click()
    r=json.loads(Path(d.value.path()).read_text());assert r['result']['overall']['worsened']==12;(DEST/'correction-report.json').write_text(json.dumps(r,ensure_ascii=False,indent=2));(DEST/'correction-demo.csv').write_text(r['text'])
    with page.expect_download() as d:page.locator('#correction-csv').click()
    assert len(Path(d.value.path()).read_text().splitlines())==241
    page.locator('#correction-archive').click();page.locator('nav a[href="#projects"]').click();page.locator('#artifact-list').get_by_text('打开预测修复').click();expect(page.locator('#correction-result')).to_be_visible();expect(page.locator('#correction-cap')).to_be_disabled()
    page.locator('#correction-file').set_input_files({'name':'same.csv','mimeType':'text/csv','buffer':r['text'].encode()});expect(page.locator('#correction-freeze')).to_be_disabled();expect(page.locator('#correction-status')).to_contain_text('本会话已评估');
    page.locator('nav a[href="#projects"]').click();page.locator('#artifact-list').get_by_text('打开预测修复').click();page.locator('#language').select_option('en');expect(page.locator('#correction h1')).to_have_text('Prediction correction');page.evaluate('scrollTo(0,0)');page.screenshot(path=str(DEST/'correction-en.png'))
    page.set_viewport_size({'width':390,'height':844});page.locator('#language').select_option('zh');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.screenshot(path=str(DEST/'correction-mobile.png'),full_page=True)
    assert not errors,errors;browser.close();print('PASS: freeze / reveal, test-lock, linked sample evidence, CSV/JSON, archive restore, upload, bilingual mobile layout')
