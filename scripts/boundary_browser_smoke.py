"""Exercise the actual page in Chromium with local files inlined (not HTTP)."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
from site_fixture import inline_page
root=Path(__file__).resolve().parents[1]/'website'
lab=root/'boundaries'
html=inline_page(lab/'index.html')
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1280,'height':1000});errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)));page.set_content(html)
    assert page.locator('#unknown').inner_text()=='1.38%'
    assert page.locator('#formula math mfrac').count()==2
    assert page.locator('#formula math').evaluate('e => getComputedStyle(e).display.includes("math") && e.getBoundingClientRect().width > 2*e.getBoundingClientRect().height')
    page.locator('#budget').select_option('1');assert page.locator('#unknown').inner_text()=='100.00%'
    page.locator('#budget').select_option('4097');assert page.locator('#unknown').inner_text()=='0.71%'
    page.locator('#model').select_option('disk');assert page.locator('#unknown').inner_text()=='0.79%'
    assert page.locator('#formula').get_attribute('data-rendered-formula')=='disk'
    page.locator('#language').select_option('zh');assert page.locator('html').get_attribute('lang')=='zh-CN'
    assert '绘制未知' in page.locator('h1').inner_text();assert page.locator('#budget').input_value()=='4097';assert page.locator('#model').input_value()=='disk'
    page.locator('#map').hover();assert '整数判别函数界' in page.locator('#inspect').inner_text()
    with page.expect_download() as dl:page.locator('#export').click()
    import json
    assert json.loads(Path(dl.value.path()).read_text())['model']=='disk'
    dest=Path(os.environ.get('SCREENSHOT_DIR','/mnt/data/stage04'));dest.mkdir(parents=True,exist_ok=True)
    page.evaluate('scrollTo(0,0)');page.screenshot(path=str(dest/'FailureAtlas-boundary-zh.png'),full_page=True)
    page.locator('#language').select_option('en');page.locator('#model').select_option('euler');page.evaluate('scrollTo(0,0)');page.screenshot(path=str(dest/'FailureAtlas-boundary-en.png'),full_page=True)
    page.set_viewport_size({'width':390,'height':844});page.locator('#language').select_option('zh');assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');page.evaluate('scrollTo(0,0)');page.screenshot(path=str(dest/'FailureAtlas-boundary-mobile.png'),full_page=True)
    assert not errors,errors
    browser.close();print('PASS: boundary controls, language state, hover, JSON export, mobile width, zero page errors')
