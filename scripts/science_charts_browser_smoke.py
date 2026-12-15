"""Real browser chart selection, evidence drilldown, export and restore."""
import json, os
from pathlib import Path
from xml.etree import ElementTree
from playwright.sync_api import sync_playwright, expect
from site_fixture import inline_page
ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.environ.get('SCREENSHOT_DIR','/mnt/data/stage20'));OUT.mkdir(parents=True,exist_ok=True)
html=inline_page(ROOT/'website/studio/index.html').replace('<head>','<head><base href="https://failureatlas.test/studio/"><script>const memory=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>memory.get(k)??null,setItem:(k,v)=>memory.set(k,String(v))}});</script>',1)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':1000},accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_default_timeout(5000);page.set_content(html);page.locator('#language').select_option('zh');page.locator('nav a[href="#projects"]').click();page.locator('#project-name').fill('模型误差可视化');page.locator('#project-form button').click();page.locator('nav a[href="#notebook"]').click()
    data='region,truth,prediction,residual,temperature\n'+''.join(f'{region},{i},{i+err},{err},{20+i/3}\n' for j,region in enumerate(['North','Central','South']) for i in range(1,31) for err in [(i%7-3)+(j*4 if i>14 else j)+(24 if j==2 and i==30 else 0)])
    (OUT/'science-demo.csv').write_text(data)
    page.locator('#nb-file').set_input_files({'name':'science-demo.csv','mimeType':'text/csv','buffer':data.encode()});expect(page.locator('#nb-assets .nb-asset')).to_have_count(1)
    page.locator('#nb-assets').get_by_text('预览',exact=True).click();preview=page.locator('.nb-inspector');expect(preview.locator('tbody tr')).to_have_count(20);preview.locator('input').fill('South');expect(preview.locator('tbody tr')).to_have_count(20);expect(preview.locator('.nb-muted')).to_contain_text('30 / 90');preview.locator('select').select_option('3');preview.get_by_text('→',exact=True).click();expect(preview.locator('tbody tr')).to_have_count(10)
    with page.expect_download() as dl:preview.get_by_text('导出筛选 CSV',exact=True).click()
    assert len(Path(dl.value.path()).read_text().splitlines())==31;preview.get_by_text('关闭',exact=True).click()
    page.locator('#nb-title').fill('预测残差与分组差异');
    def add_chart(kind,primary=None,secondary=None):
        page.locator('#nb-add button').nth(3).click();c=page.locator('.nb-cell[data-kind="chart"]').last;c.locator('select').nth(0).select_option(index=1)
        if primary:c.locator('select').nth(1).select_option(primary)
        c.locator('select').nth(2).select_option(kind)
        if secondary:c.locator('select').nth(3).select_option(secondary)
        return c
    scatter=add_chart('scatter','truth','prediction');expect(scatter.locator('svg circle')).to_have_count(90);scatter.locator('svg circle').first.click();expect(scatter.locator('.nb-chart-detail')).to_contain_text('#1:');scatter.locator('svg circle').nth(1).focus();page.keyboard.press('Enter');expect(scatter.locator('.nb-chart-detail')).to_contain_text('#2:');
    with page.expect_download() as dl:scatter.get_by_text('导出 SVG',exact=True).click()
    svg=Path(dl.value.path()).read_text();assert ElementTree.fromstring(svg).tag.endswith('svg');(OUT/'scatter.svg').write_text(svg)
    with page.expect_download() as dl:scatter.get_by_text('导出数据',exact=True).click()
    report=json.loads(Path(dl.value.path()).read_text());assert report['n']==90 and len(report['points'])==90;(OUT/'scatter.json').write_text(json.dumps(report,indent=2))
    scatter.locator('.nb-science-chart').screenshot(path=str(OUT/'scatter-zh.png'))
    box=add_chart('box','residual','region');expect(box.locator('svg rect[role=button]')).to_have_count(3);box.locator('svg rect[role=button]').last.click();expect(box.locator('.nb-chart-detail')).to_contain_text('South');expect(box.locator('svg circle')).not_to_have_count(0);box.locator('.nb-science-chart').screenshot(path=str(OUT/'box-zh.png'))
    heat=add_chart('correlation');
    for col in ['truth','prediction','residual','temperature']:heat.locator('.nb-chart-fields label').filter(has_text=col).locator('input').check()
    expect(heat.locator('svg rect[role=button]')).to_have_count(16);heat.locator('svg rect[role=button]').nth(2).click();expect(heat.locator('.nb-chart-detail')).to_contain_text('n=90');heat.locator('.nb-science-chart').screenshot(path=str(OUT/'heatmap-zh.png'))
    # New paired-difference plot and reusable publication settings.
    diff=add_chart('difference','truth','prediction')
    expect(diff.locator('.nb-science-chart > svg circle')).to_have_count(90)
    expect(diff.locator('.nb-science-chart > svg')).to_contain_text('非置信区间')
    diff.locator('.nb-science-chart > svg circle').first.click()
    expect(diff.locator('.nb-chart-detail')).to_contain_text('#1:')
    pub=diff.locator('.nb-publication');pub.locator('summary').click()
    title=pub.get_by_role('textbox',name='图表标题');title.fill('配对残差分析 / Paired residuals');title.press('Tab')
    if not pub.evaluate('e=>e.open'):pub.locator('summary').click()
    pub.get_by_role('combobox',name='配色').select_option('mono')
    if not pub.evaluate('e=>e.open'):pub.locator('summary').click()
    pub.get_by_role('combobox',name='SVG 宽度（像素）').select_option('900')
    if not pub.evaluate('e=>e.open'):pub.locator('summary').click()
    expect(pub.locator('.nb-publication-preview > svg')).to_have_attribute('width','900')
    with page.expect_download() as dl:diff.get_by_text('导出 SVG',exact=True).click()
    figure_svg=Path(dl.value.path()).read_text();root=ElementTree.fromstring(figure_svg)
    assert root.attrib['width']=='900' and 'Paired residuals' in figure_svg and 'tabindex=' not in figure_svg
    with page.expect_download() as dl:diff.get_by_text('CSV 数据表',exact=True).click()
    assert len(Path(dl.value.path()).read_text().splitlines())==91
    with page.expect_download() as dl:diff.get_by_text('LaTeX 三线表',exact=True).click()
    tex=Path(dl.value.path()).read_text();assert '\\toprule' in tex and '\\bottomrule' in tex and 'sample SD' in tex
    with page.expect_download() as dl:pub.get_by_text('导出图表证据 JSON',exact=True).click()
    frozen=json.loads(Path(dl.value.path()).read_text());assert frozen['schema']=='fa-publication-figure-1' and frozen['result']['n']==90
    assert frozen['source']['text']==data and frozen['config']['figure']['palette']=='mono'
    pub.get_by_text('归档图表证据',exact=True).click()
    diff.locator('.nb-science-chart').screenshot(path=str(OUT/'difference-publication-zh.png'))
    page.locator('#nb-save').click();expect(page.locator('#nb-state')).to_contain_text('就绪');
    page.locator('nav a[href="#projects"]').click();page.locator('#artifact-list').get_by_text('打开图表',exact=True).click();expect(page.locator('.publication-dialog > svg')).to_have_attribute('width','900');expect(page.locator('.publication-dialog')).to_contain_text('Paired residuals');page.locator('.publication-dialog').get_by_text('关闭',exact=True).click();page.locator('#artifact-list').get_by_text('打开 Notebook').click();expect(page.locator('.nb-science-chart')).to_have_count(4)
    page.locator('#language').select_option('en');expect(page.locator('.nb-science-chart')).to_have_count(4);page.locator('#language').select_option('zh');page.evaluate('scrollTo(0,0)');page.screenshot(path=str(OUT/'science-notebook-zh.png'),full_page=True)
    page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.screenshot(path=str(OUT/'science-notebook-mobile.png'),full_page=True)
    assert not errors,errors;browser.close();print('PASS: science charts, keyboard selection, SVG/JSON export, project restore, bilingual/mobile')
