"""Check the deployed Pages site, not an inline or localhost fixture."""
import os
import time
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

base = os.environ['STUDIO_LIVE_URL'].rstrip('/') + '/studio/'
expected_build = os.environ['STUDIO_EXPECTED_BUILD']
out = Path(os.environ.get('SCREENSHOT_DIR', '/tmp/failureatlas-live'))
out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    browser = p.chromium.launch()
    last = None
    for _ in range(6):
        context = browser.new_context(viewport={'width': 1440, 'height': 900})
        page = context.new_page()
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        try:
            page.goto(base + '#overview', wait_until='domcontentloaded', timeout=30000)
            assert page.locator('html').get_attribute('data-studio-build') == expected_build, 'Unexpected deployment fingerprint'
            expect(page.locator('nav a[href="#correction"]')).to_be_visible(timeout=10000)
            page.locator('#language').select_option('zh')
            expect(page.locator('nav a[href="#correction"]')).to_have_text('预测模型修复')
            assert int(page.locator('#overview-metrics strong').first.inner_text()) >= 14
            page.screenshot(path=str(out / 'live-overview-zh.png'))
            page.locator('#overview .intro-action [data-route="correction"]').click()
            expect(page.locator('#correction h1')).to_have_text('预测模型修复')
            page.locator('#correction-demo').click()
            page.locator('#correction-freeze').click()
            page.locator('#correction-evaluate').click()
            expect(page.locator('#correction-result')).to_be_visible()
            page.evaluate('scrollTo(0,0)')
            page.screenshot(path=str(out / 'live-correction-zh.png'))
            page.locator('#inference-run').click()
            expect(page.locator('#inference-result')).to_be_visible()
            expect(page.locator('#inference-summary strong').first).to_have_text('1.4083')
            expect(page.locator('#inference-forest button')).to_have_count(4)
            page.locator('#inference-forest button').nth(1).click()
            expect(page.locator('#inference-distribution-title')).to_have_text('规则命中子群')
            page.locator('#inference-card').screenshot(path=str(out / 'live-inference-zh.png'))
            page.reload()
            expect(page.locator('#correction h1')).to_have_text('预测模型修复')
            page.locator('#language').select_option('en')
            expect(page.locator('#correction h1')).to_have_text('Prediction correction')
            assert not errors, errors
            print('PASS: live Pages fingerprint, current navigation, correction run, deep link and bilingual state')
            last = None
            context.close()
            break
        except Exception as e:
            last = e
            context.close()
            time.sleep(10)
    browser.close()
    if last:
        raise last
