"""Offline Chromium integration of the exact mathematical discovery workbench."""
import json, os
from pathlib import Path
from playwright.sync_api import sync_playwright
from site_fixture import inline_page
root=Path(__file__).resolve().parents[1]
html=inline_page(root/'website/labs/counterexamples/index.html')
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1360,'height':1050},accept_downloads=True)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(html)
    assert page.locator('#witness circle').count()==6
    assert page.locator('#eval-count').inner_text()=='7,408'
    assert page.locator('#claim-formula math').count()==1
    assert page.locator('#claim-formula math').evaluate('e=>e.getBoundingClientRect().width>2*e.getBoundingClientRect().height')
    page.locator('#max-n').select_option('5');page.locator('.run-search').click();assert page.locator('#result-status').inner_text()=='Finite domain exhausted'
    page.locator('#budget').fill('1');page.locator('.run-search').click();assert page.locator('#result-status').inner_text()=='Budget exhausted'
    page.locator('#budget').fill('40000');page.locator('#FA-GRA-0002').click();assert page.locator('#witness circle').count()==5
    page.locator('#FA-MAT-0001').click();assert page.locator('#witness math').count()==4
    page.locator('#mode').select_option('shrink');page.locator('.run-search').click();assert page.locator('#trace .trace-steps span').count()==4
    page.locator('#language').select_option('zh');assert page.locator('#result-status').inner_text()=='已验证反例';assert page.locator('#mode').input_value()=='shrink'
    with page.expect_download() as dl:page.locator('#export').click()
    data=json.loads(Path(dl.value.path()).read_text());assert data['experiment']=='FA-MAT-0001' and len(data['trace'])==4 and data['locally_irreducible']
    dest=Path(os.environ.get('SCREENSHOT_DIR','/mnt/data/stage08'));dest.mkdir(parents=True,exist_ok=True)
    page.evaluate('window.scrollTo({top:0,behavior:"instant"})');page.screenshot(path=str(dest/'counter-matrix-zh.png'))
    page.locator('#mode').select_option('minimum');page.locator('#FA-GRA-0001').click();page.evaluate('window.scrollTo({top:0,behavior:"instant"})');page.screenshot(path=str(dest/'counter-graph-zh.png'))
    page.locator('#language').select_option('en');page.evaluate('window.scrollTo({top:0,behavior:"instant"})');page.screenshot(path=str(dest/'counter-graph-en.png'))
    page.set_viewport_size({'width':390,'height':844});page.locator('#language').select_option('zh');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.evaluate('window.scrollTo({top:0,behavior:"instant"})');page.screenshot(path=str(dest/'counter-mobile.png'))
    # Simulate deep-link hash navigation in the offline page.
    page.evaluate('location.hash="FA-MAT-0001"');page.wait_for_function('document.querySelector("#claim-id").textContent==="FA-MAT-0001"');assert page.locator('#witness math').count()==4
    assert not errors,errors;browser.close()
    print('PASS: exact witness, budget states, shrinking, deep link, bilingual state, MathML, export, mobile')
