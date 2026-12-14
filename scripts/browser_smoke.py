"""Optional browser integration check. Requires playwright and installed Chromium."""
import json, os
from pathlib import Path
from playwright.sync_api import sync_playwright
from site_fixture import inline_page, inject_fetch

ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    exe=os.environ.get('CHROMIUM_PATH')
    browser=p.chromium.launch(executable_path=exe,args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':1050},accept_downloads=True)
    errors=[];page.on('pageerror',lambda err:errors.append(str(err)))
    # Offline DOM integration fixture: inline the exact local CSS/JS and serve
    # the generated JSON through a fetch stub. Does not test HTTP deployment.
    fixture=(ROOT/'website/assets/atlas.json').read_text()
    html=inject_fetch(inline_page(ROOT/'website/index.html'),fixture)
    page.set_content(html)
    page.wait_for_function("document.getElementById('count').textContent !== '–'",timeout=5000)
    assert int(page.locator('#runs').inner_text())==sum(len(e['results']) for e in json.loads(fixture)['experiments'])
    assert page.locator('#phase-chart rect').count()==400
    assert page.locator('#mechanism-formula math').count()==1
    assert page.locator('.entry-card').count()==4
    assert page.locator('#directory-count').inner_text()=='17 of 17 experiments'
    page.locator('#directory-query').fill('calibration');assert page.locator('.directory-item').count()==1
    assert 'labs/ml/' in page.locator('.directory-item').get_attribute('href')
    page.locator('#directory-query').fill('');page.locator('#directory-domain').select_option('graph-theory');assert page.locator('.directory-item').count()==2
    page.locator('#directory-domain').select_option('');page.locator('#directory-evidence').select_option('bounded');assert int(page.locator('#directory-count').inner_text().split()[0])>=3
    page.locator('#directory-evidence').select_option('');page.locator('#directory-more').click();assert page.locator('.directory-item').count()==12
    page.locator('#directory-query').fill('不相关的测试词');assert page.locator('.directory-item').count()==0
    page.locator('#directory-query').fill('');page.locator('#directory-query').blur();page.keyboard.press('/');assert page.locator('#directory-query').evaluate('e=>document.activeElement===e')
    assert page.locator('.site-header nav a').count()==5
    assert page.locator('.hero-graphic math').evaluate('e => e.getBoundingClientRect().width > 2*e.getBoundingClientRect().height')
    assert page.locator('#mechanism-formula math').evaluate('e => getComputedStyle(e).display.includes("math")')
    assert page.locator('#status').text_content()=='reliable'
    page.locator('#parameter').fill('11')  # h=1.2
    assert page.locator('#status').text_content()=='failure'
    assert page.locator('#param-value').inner_text()=='1.2'
    page.locator('#language').select_option('zh')
    page.locator('#directory-query').fill('置信度');assert page.locator('.directory-item').count()==1;page.locator('#directory-query').fill('')
    assert page.locator('html').get_attribute('lang')=='zh-CN'
    assert page.locator('#status').inner_text()=='失效'
    assert page.locator('#param-value').inner_text()=='1.2'
    assert page.locator('#experiment-title').inner_text()=='显式欧拉法稳定性'
    assert '步长 h' in page.locator('#param-label').inner_text()
    assert '渐近稳定' in page.locator('#explanation').inner_text()
    assert '欧拉法' in page.locator('#legend').inner_text()
    page.locator('#filter').select_option('Statistics')
    assert page.locator('#filter option:checked').inner_text()=='概率统计'
    page.locator('#language').select_option('en')
    assert page.locator('#filter').input_value()=='Statistics'
    assert page.locator('#filter option:checked').inner_text()=='Statistics'
    page.locator('#filter').select_option('')
    page.locator('#filter').select_option('Statistics')
    assert page.locator('.experiment-button').count()==2
    page.locator('[data-id="FA-STAT-0002"]').click()
    assert page.locator('#status').text_content()=='failure'
    assert page.locator('#mechanism-formula').get_attribute('data-rendered-formula')=='FA-STAT-0002'
    with page.expect_download() as dl:
        page.locator('#download').click()
    exported=json.loads(dl.value.path().read_text())
    assert exported['experiment']=='FA-STAT-0002'
    assert exported['result']['parameter']==.2
    page.locator('#phase-chart rect').first.focus()
    assert 'h=0.1' in page.locator('#phase-info').inner_text()
    page.locator('#filter').select_option('')
    page.locator('[data-id="FA-NUM-0001"]').click()
    page.evaluate('window.scrollTo(0,0)')
    if os.environ.get('SCREENSHOT_DIR'):
        dest=Path(os.environ['SCREENSHOT_DIR']);dest.mkdir(parents=True,exist_ok=True)
        page.screenshot(path=str(dest/'FailureAtlas-desktop.png'),full_page=True)
    page.set_viewport_size({'width':390,'height':844})
    assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
    page.locator('#parameter').fill('11')
    assert page.locator('#status').text_content()=='failure'
    page.locator('#language').select_option('zh')
    assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
    if os.environ.get('SCREENSHOT_DIR'):
        page.screenshot(path=str(dest/'FailureAtlas-mobile.png'),full_page=True)
    page.set_viewport_size({'width':1440,'height':1050})
    if os.environ.get('SCREENSHOT_DIR'):
        page.screenshot(path=str(dest/'FailureAtlas-zh.png'),full_page=True)
    assert not errors, errors
    browser.close()
    print('PASS: browser load, 187 configurations, 400 phase cells, slider, filters, JSON download, keyboard focus, mobile width, no page errors')
