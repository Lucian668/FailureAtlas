"""Exercise actual Certificate Studio HTML/CSS/JS with Chromium offline."""
import json, os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from site_fixture import inline_page
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from failureatlas.certify import verify
html=inline_page(root/'website/labs/certify/index.html')
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':1000},accept_downloads=True)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(html)
    expect(page.locator('#unknown')).to_have_text('6.78%');assert page.locator('#formula math').count()==2
    old=page.locator('#point').inner_text();page.locator('#map').focus();page.keyboard.press('ArrowRight');assert page.locator('#point').inner_text()!=old
    page.locator('#zoom-in').click();assert page.locator('#zoom-out').is_enabled();page.locator('#zoom-reset').click();assert page.locator('#zoom-out').is_disabled()
    page.locator('#strategy').select_option('natural');expect(page.locator('#unknown')).to_have_text('29.74%');page.locator('.method-row').nth(2).click();expect(page.locator('#unknown')).to_have_text('6.78%')
    page.locator('#method-legend button').first.click();assert page.locator('#chart polyline').count()==2;page.locator('#method-legend button').first.click()
    old=page.locator('#point').inner_text();page.locator('#levels input').fill('64');assert page.locator('#point').inner_text()!=old
    page.locator('#terms input').first.fill('-2');assert page.locator('#export').is_disabled();page.locator('#run').click();assert page.locator('#export').is_enabled()
    page.locator('#add').click();assert page.locator('#terms .term').count()==6;page.locator('#terms button').last.click();assert page.locator('#terms .term').count()==5
    page.locator('#terms select').nth(1).select_option('-1,-1');page.locator('#run').click();expect(page.locator('#error')).to_contain_text('Invalid model');assert page.locator('#export').is_disabled()
    page.locator('#preset').select_option('tangent');page.locator('#run').click();assert page.locator('#export').is_enabled();page.locator('#preset').select_option('coupled');page.locator('#run').click()
    with page.expect_download() as dl:page.locator('#export').click()
    evidence=json.loads(Path(dl.value.path()).read_text());assert verify(evidence)
    with page.expect_download() as dl:page.locator('#latex').click()
    assert 'x_{1}x_{2}' in Path(dl.value.path()).read_text()
    with page.expect_download() as dl:page.locator('#csv').click()
    assert Path(dl.value.path()).read_text().startswith('strategy,evaluations,safe,fail,unknown,total')
    page.locator('#file').set_input_files({'name':'model.json','mimeType':'application/json','buffer':json.dumps(evidence['proposal']).encode()});expect(page.locator('#export')).to_be_disabled();page.locator('#run').click();expect(page.locator('#unknown')).to_have_text('6.78%')
    page.locator('#language').select_option('zh');expect(page.locator('h1')).to_have_text('失效认证工作台');expect(page.locator('#unknown')).to_have_text('6.78%')
    dest=Path(os.environ.get('SCREENSHOT_DIR','/mnt/data/stage12'));dest.mkdir(parents=True,exist_ok=True);page.screenshot(path=str(dest/'certify-zh.png'));page.locator('.convergence').scroll_into_view_if_needed();page.screenshot(path=str(dest/'certify-convergence-zh.png'))
    page.locator('#language').select_option('en');page.evaluate('scrollTo(0,0)');page.screenshot(path=str(dest/'certify-en.png'));page.set_viewport_size({'width':390,'height':844});page.locator('#language').select_option('zh');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.evaluate('scrollTo(0,0)');page.screenshot(path=str(dest/'certify-mobile.png'),full_page=True)
    assert not errors,errors;browser.close();print('PASS: model editor, validation, import, MathML, zoom, point and slice controls, method toggle, exports, Python replay, bilingual mobile')
