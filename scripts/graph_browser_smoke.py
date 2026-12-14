"""Offline Chromium graph UI smoke test, with real files and JSON fetch fixture."""
import json, os
from pathlib import Path
from playwright.sync_api import sync_playwright
from site_fixture import inline_page, inject_fetch
root=Path(__file__).resolve().parents[1]/'website';lab=root/'graph'
data=(lab/'graph.json').read_text()
html=inject_fetch(inline_page(lab/'index.html'),data)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1280,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(html);page.locator('#node-title').wait_for();assert page.locator('#node-title').inner_text()=='Iterative amplification'
    assert page.locator('#results button').count()==len(json.loads(data)['nodes'])
    page.locator('#query').fill('显式欧拉法');assert page.locator('#results button').count()==1;page.locator('#results button').click();assert 'FA-NUM-0001' in page.locator('#node-id').inner_text();assert 'experiment=FA-NUM-0001' in page.locator('#node-meta a').get_attribute('href')
    page.locator('#language').select_option('zh');assert page.locator('#node-title').inner_text()=='显式欧拉法稳定性';assert page.locator('#query').input_value()=='显式欧拉法';assert page.locator('#results button').count()==1
    page.locator('#from').select_option('FA-NUM-0003');page.locator('#to').select_option('FA-DYN-0001');assert '没有关联路径' in page.locator('#path').inner_text();page.locator('#scope').check();assert '有限计算证据' in page.locator('#path').inner_text()
    page.locator('#query').fill('FA-ML-0003');page.locator('#results button').click();assert page.locator('#node-meta a').get_attribute('href')=='../labs/ml/#FA-ML-0003';page.locator('#query').fill('显式欧拉法');page.locator('#kind').select_option('mechanism');assert page.locator('#results button').count()==0;page.locator('#kind').select_option('');page.locator('#query').fill('');page.locator('#results button').filter(has_text='M-ITER').click()
    page.locator('#query').fill('FA-MAT-0001');page.locator('#results button').click();assert page.locator('#node-meta a').get_attribute('href')=='../labs/counterexamples/#FA-MAT-0001'
    page.locator('#query').fill('FA-NUM-0005');page.locator('#results button').click();assert page.locator('#node-meta a').get_attribute('href')=='../labs/compare/#FA-NUM-0005'
    page.locator('#query').fill('E-FINITE');page.locator('#results button').click();assert int(page.locator('#map').get_attribute('viewBox').split()[-1])>=320
    page.locator('#query').fill('');page.locator('#results button').filter(has_text='M-ITER').click()
    with page.expect_download() as dl:page.locator('#export').click()
    assert json.loads(Path(dl.value.path()).read_text())==json.loads(data)
    dest=Path(os.environ.get('SCREENSHOT_DIR','/mnt/data/stage05'));dest.mkdir(parents=True,exist_ok=True)
    page.evaluate('scrollTo(0,0)');page.screenshot(path=str(dest/'FailureAtlas-graph-zh.png'),full_page=True)
    page.locator('#language').select_option('en');assert page.locator('#scope').is_checked();assert page.locator('#from').input_value()=='FA-NUM-0003';page.evaluate('scrollTo(0,0)');page.screenshot(path=str(dest/'FailureAtlas-graph-en.png'),full_page=True)
    page.set_viewport_size({'width':390,'height':844});page.locator('#language').select_option('zh');assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');page.evaluate('scrollTo(0,0)');page.screenshot(path=str(dest/'FailureAtlas-graph-mobile.png'),full_page=True)
    assert not errors,errors;browser.close();print('PASS: bilingual graph search, node selection, evidence paths, JSON export, mobile, zero page errors')
