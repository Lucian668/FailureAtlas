"""Offline Chromium integration of actual Stage 03 source. No external network."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
LAB=ROOT/'website/labs'
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1280,'height':1000});errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    html=(LAB/'index.html').read_text().replace('<link rel="stylesheet" href="style.css">','<style>'+(LAB/'style.css').read_text()+'</style>')
    for name in ['model.js','lab.js']:
        html=html.replace(f'<script src="{name}"></script>','<script>'+(LAB/name).read_text()+'</script>')
    page.set_content(html)
    assert 'Minimum counterexample: 6' in page.locator('#coin-result').inner_text()
    counts=page.locator('#newton-info').inner_text();assert sum(map(int,__import__('re').findall(r'\d+',counts)))==360**2
    page.locator('#width').select_option('2');assert page.locator('#newton-info').inner_text()!=counts
    page.locator('#r').fill('2.8');assert '-0.22314' in page.locator('#lyapunov').inner_text()
    page.locator('#language').select_option('zh');assert page.locator('html').get_attribute('lang')=='zh-CN'
    assert '最小反例金额：6' in page.locator('#coin-result').inner_text();assert page.locator('#width').input_value()=='2';assert page.locator('#r').input_value()=='2.8'
    page.locator('#coins').fill('1,5,10,25');page.locator('#coin-form button').click();assert '未发现反例' in page.locator('#coin-result').inner_text()
    page.locator('#coins').fill('3,4');page.locator('#coin-form button').click();assert '输入无效' in page.locator('#coin-result').inner_text()
    page.locator('#coins').fill('1,3,4');page.locator('#coin-form button').click();page.locator('#width').select_option('4');page.locator('#r').fill('3.9');page.evaluate('scrollTo(0,0)')
    dest=Path(os.environ['SCREENSHOT_DIR']) if os.environ.get('SCREENSHOT_DIR') else None
    if dest:dest.mkdir(parents=True,exist_ok=True)
    if dest:page.screenshot(path=str(dest/'FailureAtlas-labs-zh.png'),full_page=True)
    page.locator('#language').select_option('en');page.evaluate('scrollTo(0,0)')
    if dest:page.screenshot(path=str(dest/'FailureAtlas-labs-en.png'),full_page=True)
    page.set_viewport_size({'width':390,'height':844});page.locator('#language').select_option('zh');assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');page.evaluate('scrollTo(0,0)')
    if dest:page.screenshot(path=str(dest/'FailureAtlas-labs-mobile.png'),full_page=True)
    assert not errors,errors
    browser.close();print('PASS: all three labs, deterministic readouts, language state, invalid input, mobile width, zero page errors')
