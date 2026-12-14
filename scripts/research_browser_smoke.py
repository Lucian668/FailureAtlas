"""Offline Chromium interaction and independent Python replay checks."""
import json, os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from site_fixture import inline_page
root=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(root))
from failureatlas.research import verify
html=inline_page(root/'website/labs/research/index.html')
# Offline origin has no localStorage; use a fixture to exercise journal logic.
html=html.replace('<body class="page-research">', '<body class="page-research"><script>const storageFixture=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>storageFixture.get(k)||null,setItem:(k,v)=>storageFixture.set(k,v)}});</script>',1)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1360,'height':1040},accept_downloads=True)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(html)
    assert page.locator('#rows tr').count()==4,errors
    assert page.locator('math').count()==1
    assert '0.71%' in page.locator('#rows tr').last.inner_text()
    page.locator('#template').select_option('counterexample-budget');page.locator('#run').click();assert 'Found' in page.locator('#rows tr').last.inner_text()
    with page.expect_download() as dl:page.locator('#export').click()
    assert verify(json.loads(Path(dl.value.path()).read_text()))
    page.locator('#save').click();assert page.locator('#journal button').count()==1
    page.locator('#template').select_option('boundary-budget');page.locator('#journal button').first.click();assert page.locator('#template').input_value()=='counterexample-budget';assert page.locator('#export').is_disabled()
    page.locator('#template').select_option('comparison-tolerance');page.locator('#run').click();assert '89.94%' in page.locator('#rows tr').nth(1).inner_text()
    page.locator('#proposal').fill('{"code":"alert(1)"}');page.locator('#run').click();assert page.locator('#error').inner_text();assert page.locator('#export').is_disabled()
    page.locator('#reset').click();page.locator('#run').click();s=page.locator('#proposal').input_value()
    page.locator('#language').select_option('zh');assert page.locator('#proposal').input_value()==s;assert page.locator('#rows tr').count()==4
    with page.expect_download() as dl:page.locator('#export').click()
    assert verify(json.loads(Path(dl.value.path()).read_text()))
    dest=Path(os.environ.get('SCREENSHOT_DIR','/mnt/data/stage10'));dest.mkdir(parents=True,exist_ok=True)
    page.locator('#template').select_option('boundary-budget');page.locator('#run').click();page.evaluate("scrollTo({top:0,behavior:'instant'})");page.screenshot(path=str(dest/'research-zh.png'),full_page=True)
    page.locator('#results').scroll_into_view_if_needed();page.screenshot(path=str(dest/'research-results-zh.png'))
    page.locator('#language').select_option('en');page.evaluate("scrollTo({top:0,behavior:'instant'})");page.screenshot(path=str(dest/'research-en.png'),full_page=True)
    page.set_viewport_size({'width':390,'height':844});page.locator('#language').select_option('zh');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.evaluate("scrollTo({top:0,behavior:'instant'})");page.screenshot(path=str(dest/'research-mobile.png'),full_page=True)
    assert not errors,errors;browser.close();print('PASS: research UI, bilingual state, invalid input, MathML, independent export replay, mobile')
