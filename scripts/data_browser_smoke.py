"""Real Chromium native data audit, linked plots, export and project restore."""
import json, os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from site_fixture import inline_page
ROOT=Path(__file__).resolve().parents[1]
DEST=Path(os.environ.get('SCREENSHOT_DIR','/mnt/data/stage15'));DEST.mkdir(parents=True,exist_ok=True)
html=inline_page(ROOT/'website/studio/index.html').replace('<head>','<head><base href="https://failureatlas.test/studio/"><script>const memory=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>memory.get(k)??null,setItem:(k,v)=>memory.set(k,String(v))}});</script>',1)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox']);page=browser.new_page(viewport={'width':1440,'height':1000},accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(html);page.locator('#language').select_option('zh');page.locator('nav a[href="#projects"]').click();page.locator('#project-name').fill('预测模型可靠性审计');page.locator('#project-form button').click()
    page.keyboard.press('Control+k');page.locator('#command-query').fill('数据诊断');page.locator('#command-items button').click();expect(page.locator('#data')).to_be_visible();page.locator('#data-demo').click();expect(page.locator('#data-result')).to_be_visible();expect(page.locator('#data-rule-title')).to_have_text('region = south  ∧  temperature > 27');assert page.locator('#data-metrics strong').all_text_contents()[1]=='5.881';assert page.locator('#data-scatter circle').count()==240
    page.locator('#data-worst button').first.click();expect(page.locator('#data-point')).to_contain_text('绝对误差');assert page.locator('#data-point dl').count()==1
    page.locator('#data-ranking button').nth(1).click();expect(page.locator('#data-rule-title')).to_have_text('region = south  ∧  temperature > 21');page.locator('#data-part-d').click();assert page.locator('#data-metrics strong').all_text_contents()[1]=='5.598';page.locator('#data-part-v').click();page.locator('#data-ranking button').first.click()
    page.evaluate('scrollTo(0,0)');page.screenshot(path=str(DEST/'data-zh.png'));page.locator('#data-ranking').scroll_into_view_if_needed();page.screenshot(path=str(DEST/'data-ranking-zh.png'))
    with page.expect_download() as dl:page.locator('#data-export-report').click()
    report=json.loads(Path(dl.value.path()).read_text());assert report['result']['groups'][0]['validation']['mae']==19;assert report['result']['groups'][0]['validation']['n']==33
    (DEST/'data-audit-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));(DEST/'synthetic-predictions.csv').write_text(report['text'])
    with page.expect_download() as dl:page.locator('#data-export-rows').click()
    assert len(Path(dl.value.path()).read_text().splitlines())==34
    page.locator('#data-archive').click();page.locator('nav a[href="#projects"]').click();expect(page.locator('#artifact-list')).to_contain_text('数据诊断');page.locator('#artifact-list').get_by_text('打开数据诊断').click();expect(page.locator('#data-rule-title')).to_have_text('region = south  ∧  temperature > 27')
    page.locator('#data-support').fill('20');expect(page.locator('#data-archive')).to_be_disabled();page.locator('#data-run').click();expect(page.locator('#data-archive')).to_be_enabled()
    # Actual file upload and fresh run, with project state retained.
    page.locator('#data-file').set_input_files({'name':'predictions.csv','mimeType':'text/csv','buffer':report['text'].encode()});expect(page.locator('#data-source')).to_have_text('predictions.csv');expect(page.locator('#data-result')).to_be_hidden();page.locator('#data-run').click();expect(page.locator('#data-result')).to_be_visible()
    # Synthetic paired witness: all four categories, excluded ID, frozen archive.
    page.locator('#paired-panel > summary').click()
    page.locator('#paired-demo').click()
    expect(page.locator('#paired-result')).to_contain_text('-20.00 pp')
    expect(page.locator('#paired-result .paired-metrics strong')).to_have_text(['5','60.00%','40.00%','-20.00 pp'])
    page.locator('.paired-filters [data-transition="introduced"]').click()
    expect(page.locator('#paired-result .paired-pagination')).to_contain_text('新增错误 · 1')
    expect(page.locator('#paired-result .paired-pagination + .paired-table-wrap tbody tr')).to_have_count(1)
    expect(page.locator('#paired-result .paired-pagination + .paired-table-wrap tbody')).to_contain_text('s2')
    with page.expect_download() as dl:page.locator('#paired-export').click()
    paired=json.loads(Path(dl.value.path()).read_text());assert paired['result']['summary']['counts']=={'stable-correct':1,'repaired':2,'introduced':1,'persistent':1}
    assert paired['result']['excluded'][0]['id']=='s5'
    page.locator('#paired-archive').click();page.locator('nav a[href="#projects"]').click()
    page.locator('#artifact-list').get_by_text('打开配对分析',exact=True).click()
    expect(page.locator('#paired-result')).to_contain_text('-20.00 pp')
    page.locator('#paired-mode').select_option('regression');expect(page.locator('#paired-archive')).to_be_disabled()
    page.locator('#paired-mode').select_option('classification');page.locator('#paired-run').click()
    page.locator('#paired-panel').scroll_into_view_if_needed();page.screenshot(path=str(DEST/'paired-audit-zh.png'))
    # Synthetic shift audit: support gate, signed decomposition, archive/reopen.
    page.locator('#shift-panel > summary').click()
    page.locator('#shift-demo').click()
    expect(page.locator('#shift-result .shift-gate')).to_have_attribute('data-gate','pass')
    expect(page.locator('#shift-result .shift-component strong')).to_have_text(['+24.00 pp','+10.00 pp','+1.45 pp'])
    expect(page.locator('#shift-robustness')).to_be_visible()
    expect(page.locator('#shift-robustness .paired-metrics strong')).to_have_text(['2/2','0/2','0','0'])
    with page.expect_download() as dl:page.locator('#shift-robustness').get_by_text('导出稳健性 JSON',exact=True).click()
    robustness=json.loads(Path(dl.value.path()).read_text())
    assert robustness['counts']['passing']==0 and len(robustness['cases'])==2
    assert abs(robustness['ranges']['conditional']['min']-.1)<1e-12
    page.locator('#shift-result [data-shift-filter="excluded"]').click()
    expect(page.locator('#shift-result > .paired-table-wrap tbody tr')).to_have_count(2)
    expect(page.locator('#shift-result > .paired-table-wrap tbody')).to_contain_text('A-only')
    with page.expect_download() as dl:page.locator('#shift-export').click()
    shift=json.loads(Path(dl.value.path()).read_text());assert abs(shift['result']['residual'])<1e-12
    assert shift['result']['support']['strata']==2
    page.locator('#shift-archive').click();page.locator('nav a[href="#projects"]').click()
    page.locator('#artifact-list').get_by_text('打开机制归因',exact=True).click()
    expect(page.locator('#shift-result .shift-gate')).to_have_attribute('data-gate','pass')
    page.locator('#shift-minCoverage').fill('95');expect(page.locator('#shift-archive')).to_be_disabled()
    page.locator('#shift-run').click();expect(page.locator('#shift-result .shift-gate')).to_have_attribute('data-gate','insufficient')
    page.locator('#shift-minSupport').fill('81');page.locator('#shift-run').click()
    expect(page.locator('#shift-result')).to_contain_text('没有符合门槛的共同条件单元')
    expect(page.locator('#shift-result .shift-component')).to_have_count(0)
    page.locator('#shift-demo').click();page.locator('#shift-panel').scroll_into_view_if_needed()
    page.screenshot(path=str(DEST/'shift-audit-zh.png'))
    page.locator('#language').select_option('en');expect(page.locator('#data h1')).to_have_text('Find where your model fails');page.evaluate('scrollTo(0,0)');page.screenshot(path=str(DEST/'data-en.png'))
    page.set_viewport_size({'width':390,'height':844});page.locator('#language').select_option('zh');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.screenshot(path=str(DEST/'data-mobile.png'),full_page=True)
    assert not errors,errors;browser.close();print('PASS: upload, discovery/holdout audit, linked scatter and table, report and subgroup CSV, project restore, stale result protection, bilingual responsive UI')
