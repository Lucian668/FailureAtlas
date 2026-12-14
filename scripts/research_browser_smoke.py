"""Offline Chromium: actual UI, proposal editing, comparison, exports and replay."""
import json, os, sys, csv
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from site_fixture import inline_page
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from failureatlas.research import verify, proposal
html=inline_page(root/'website/labs/research/index.html')
html=html.replace('<body class="page-research">','<body class="page-research"><script>const storageFixture=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>storageFixture.get(k)||null,setItem:(k,v)=>storageFixture.set(k,v)}});</script>',1)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':1000},accept_downloads=True)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(html)
    def run():
        page.locator('#run').click();expect(page.locator('#export')).to_be_enabled(timeout=10000)
    assert page.locator('#rows tr').count()==4
    assert page.locator('math').count()==1
    assert '0.71%' in page.locator('#rows tr').last.inner_text()
    page.locator('#save').click();assert page.locator('.journal-entry').count()==1
    page.locator('#field-model').select_option('disk');run()
    page.locator('.journal-entry button').nth(1).click();assert page.locator('#compare-note').inner_text();assert page.locator('#plot polyline[stroke-dasharray]').count()==3
    page.locator('#clear-compare').click();assert not page.locator('#compare-note').inner_text()
    page.locator('#axis').select_option('log');page.locator('#plot').focus();page.keyboard.press('ArrowLeft');assert '1025' in page.locator('#point').inner_text()
    page.locator('#legend button').first.click();assert page.locator('#legend button').first.get_attribute('aria-pressed')=='false'
    page.locator('#rows tr').first.focus();page.keyboard.press('ArrowDown');assert '257' in page.locator('#point').inner_text()
    with page.expect_download() as dl:page.locator('#csv').click()
    with open(dl.value.path(),encoding='utf-8') as f:assert len(list(csv.reader(f)))==5
    page.locator('#template').select_option('counterexample-budget');run();assert 'Found' in page.locator('#rows tr').last.inner_text()
    with page.expect_download() as dl:page.locator('#export').click()
    assert verify(json.loads(Path(dl.value.path()).read_text()))
    page.locator('#save').click();assert page.locator('.journal-entry').count()==2
    page.locator('#template').select_option('boundary-budget');page.locator('.journal-open').first.click();assert page.locator('#template').input_value()=='counterexample-budget';assert page.locator('#export').is_disabled()
    page.locator('#template').select_option('comparison-tolerance');run();assert '89.94%' in page.locator('#rows tr').nth(1).inner_text()
    page.locator('#advanced summary').click();page.locator('#proposal').fill('{"code":"alert(1)"}');page.locator('#run').click();expect(page.locator('#error')).not_to_be_empty();assert page.locator('#export').is_disabled()
    page.locator('#reset').click();run();s=page.locator('#proposal').input_value()
    page.locator('#language').select_option('zh');assert page.locator('#proposal').input_value()==s;assert page.locator('#rows tr').count()==4
    # Import a real high-dimensional proposal and verify exported results independently.
    page.locator('#file').set_input_files({'name':'proposal.json','mimeType':'application/json','buffer':json.dumps(proposal('highdim-budget')).encode()})
    expect(page.locator('#template')).to_have_value('highdim-budget');run();assert '24.95%' in page.locator('#rows tr').last.inner_text()
    assert page.locator('#formula').get_attribute('data-rendered-formula')=='highdim-sphere'
    old=page.locator('#slice-legend').inner_text();page.locator('#slice-level').fill('32');assert page.locator('#slice-legend').inner_text()!=old
    old=page.locator('#slice-readout').inner_text();page.locator('#slice-plot').focus();page.keyboard.press('ArrowRight');assert page.locator('#slice-readout').inner_text()!=old
    page.locator('#slice-level').fill('16')
    page.locator('#field-model').select_option('plane');assert page.locator('#formula').get_attribute('data-rendered-formula')=='highdim-plane'
    page.locator('#field-dimension').fill('8');page.locator('#field-dimension').press('Tab');run()
    with page.expect_download() as dl:page.locator('#export').click()
    assert verify(json.loads(Path(dl.value.path()).read_text()))
    page.locator('#save').click();assert page.locator('.journal-entry').count()==3
    page.locator('#field-dimension').fill('4');page.locator('#field-dimension').press('Tab');run();page.locator('.journal-entry button').nth(1).click();assert page.locator('#compare-note').inner_text()
    dest=Path(os.environ.get('SCREENSHOT_DIR','/mnt/data/stage11'));dest.mkdir(parents=True,exist_ok=True)
    page.locator('#advanced summary').click();page.evaluate("scrollTo({top:0,behavior:'instant'})");page.screenshot(path=str(dest/'studio-zh.png'))
    page.locator('#results').scroll_into_view_if_needed();page.screenshot(path=str(dest/'studio-comparison-zh.png'))
    page.locator('#slice-panel').scroll_into_view_if_needed();page.screenshot(path=str(dest/'studio-slice-zh.png'))
    page.locator('#language').select_option('en');page.evaluate("scrollTo({top:0,behavior:'instant'})");page.screenshot(path=str(dest/'studio-en.png'))
    page.set_viewport_size({'width':390,'height':844});page.locator('#language').select_option('zh');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.evaluate("scrollTo({top:0,behavior:'instant'})");page.screenshot(path=str(dest/'studio-mobile.png'),full_page=True)
    page.locator('.journal-entry button').nth(2).click();assert page.locator('.journal-entry').count()==2
    assert not errors,errors;browser.close();print('PASS: visual editor, JSON import, comparison, plot/row keyboard, series toggle, CSV, independent evidence replay, journal, language, mobile')
