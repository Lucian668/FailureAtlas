"""Offline browser fixture for the real ML laboratory assets."""
import json, os
from pathlib import Path
from playwright.sync_api import sync_playwright
from site_fixture import inline_page
root=Path(__file__).resolve().parents[1]
html=inline_page(root/'website/labs/ml/index.html')
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1360,'height':1040},accept_downloads=True)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(html)
    assert page.locator('#distance-accuracy').inner_text()=='59.8%', (page.locator('#distance-accuracy').inner_text(),errors)
    assert page.locator('math').count()==5
    assert page.locator('[data-formula="ml-distance"] math').evaluate('e=>e.getBoundingClientRect().width>2*e.getBoundingClientRect().height')
    page.locator('#dimension').fill('0');assert page.locator('#distance-accuracy').inner_text()=='100.0%'
    page.locator('#dimension').fill('128');assert page.locator('#distance-accuracy').inner_text()!='100.0%'
    page.locator('#test').fill('10');assert page.locator('#shift-test').inner_text()=='10.0%'
    page.locator('#train').fill('75');assert page.locator('#shift-test').inner_text()=='75.0%'
    page.locator('#temp').fill('2');assert page.locator('#cal-gap').inner_text()=='0.0%';assert page.locator('#cal-accuracy').inner_text()=='75.0%'
    page.locator('#language').select_option('zh');assert page.locator('html').get_attribute('lang')=='zh-CN';assert page.locator('#dimension').input_value()=='128';assert page.locator('#temp').input_value()=='2'
    with page.expect_download() as dl:page.locator('[data-export="FA-ML-0003"]').click()
    data=json.loads(Path(dl.value.path()).read_text());assert data['experiment']=='FA-ML-0003' and data['result']['temp']==2
    page.locator('#dimension').fill('32');page.locator('#train').fill('95');page.locator('#temp').fill('1')
    dest=Path(os.environ.get('SCREENSHOT_DIR','/mnt/data/stage07'));dest.mkdir(parents=True,exist_ok=True)
    page.evaluate("window.scrollTo({top:0,behavior:'instant'})");page.screenshot(path=str(dest/'ml-zh.png'))
    page.evaluate("document.getElementById('FA-ML-0003').scrollIntoView({behavior:'instant',block:'start'})");page.screenshot(path=str(dest/'ml-calibration-zh.png'))
    page.locator('#language').select_option('en');page.evaluate("window.scrollTo({top:0,behavior:'instant'})");page.screenshot(path=str(dest/'ml-en.png'))
    page.set_viewport_size({'width':390,'height':844});page.locator('#language').select_option('zh');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.evaluate("window.scrollTo({top:0,behavior:'instant'})");page.screenshot(path=str(dest/'ml-mobile.png'))
    assert not errors,errors;browser.close()
    print('PASS: ML controls, math rendering, bilingual state, JSON export, responsive layout')
