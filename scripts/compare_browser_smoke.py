"""Offline Chromium checks using the actual comparison assets."""
import json, os
from pathlib import Path
from playwright.sync_api import sync_playwright
from site_fixture import inline_page
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from failureatlas.compare import compare
root=Path(__file__).resolve().parents[1]
html=inline_page(root/'website/labs/compare/index.html')
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1360,'height':1040},accept_downloads=True)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(html)
    assert page.locator('#both').inner_text()=='81.9%',errors
    assert page.locator('math').count()==4
    assert page.locator('#summary-rows tr').count()==4
    page.locator('#b').select_option('implicit');page.locator('#tol').select_option('0.001');page.locator('#cost').fill('8')
    page.locator('#i').fill('4');page.locator('#n').fill('1');assert 'Not strictly stable' in page.locator('#case-rows tr').first.inner_text()
    page.locator('#map').focus();page.keyboard.press('ArrowRight');assert page.locator('#n').input_value()=='2'
    page.locator('#language').select_option('zh');assert page.locator('html').get_attribute('lang')=='zh-CN';assert page.locator('#b').input_value()=='implicit';assert page.locator('#cost').input_value()=='8';assert page.locator('#tol').input_value()=='0.001'
    with page.expect_download() as dl:page.locator('#export').click()
    assert json.loads(Path(dl.value.path()).read_text())==compare('euler','implicit',.001,8)
    page.locator('#b').select_option('rk4');page.locator('#tol').select_option('0.01');page.locator('#cost').fill('4');page.locator('#i').fill('32');page.locator('#n').fill('8')
    dest=Path(os.environ.get('SCREENSHOT_DIR','/mnt/data/stage09'));dest.mkdir(parents=True,exist_ok=True)
    page.evaluate("scrollTo({top:0,behavior:'instant'})");page.screenshot(path=str(dest/'compare-zh.png'),full_page=True)
    page.evaluate("document.querySelector('.bench').scrollIntoView({behavior:'instant'})");page.screenshot(path=str(dest/'compare-workspace-zh.png'))
    page.locator('#language').select_option('en');page.evaluate("scrollTo({top:0,behavior:'instant'})");page.screenshot(path=str(dest/'compare-en.png'),full_page=True)
    page.set_viewport_size({'width':390,'height':844});page.locator('#language').select_option('zh');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.evaluate("scrollTo({top:0,behavior:'instant'})");page.screenshot(path=str(dest/'compare-mobile.png'),full_page=True)
    assert not errors,errors;browser.close()
    print('PASS: comparison, bilingual state, math, keyboard, export parity, mobile')
