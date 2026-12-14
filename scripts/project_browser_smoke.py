"""Exercise project archive and real differential minimization in a Chromium fixture."""
import json, os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from site_fixture import inline_page
ROOT=Path(__file__).resolve().parents[1]
DEST=Path(os.environ.get('SCREENSHOT_DIR','/mnt/data/stage14'));DEST.mkdir(parents=True,exist_ok=True)
html=inline_page(ROOT/'website/studio/index.html')
html=html.replace('<head>','<head><base href="https://failureatlas.test/studio/"><script>const memory=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>memory.get(k)??null,setItem:(k,v)=>memory.set(k,String(v))}});</script>',1)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':1000},accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(html);page.locator('#language').select_option('zh')
    page.locator('nav a[href="#projects"]').click();expect(page.locator('#projects')).to_be_visible();page.locator('#project-name').fill('整数求和算法审计');page.locator('#project-form button').click();expect(page.locator('#project-title')).to_have_text('整数求和算法审计')
    page.locator('nav a[href="#code"]').click();page.locator('#judge-mode').select_option('reference');page.locator('#project-save-suite').click();page.locator('#run').click();expect(page.locator('#run')).to_be_enabled(timeout=20000);expect(page.locator('#result-rows')).to_contain_text('错误答案');page.locator('#project-save-report').click()
    page.locator('#reduce-start').click();expect(page.locator('#reduce-use')).to_be_enabled(timeout=45000);expect(page.locator('#reduce-input')).to_have_text('1\n-1\n');expect(page.locator('#reduce-expected')).to_have_text('-1\n');expect(page.locator('#reduce-actual')).to_have_text('0\n')
    page.locator('#reduce-archive').click();page.locator('#reduction').scroll_into_view_if_needed();page.screenshot(path=str(DEST/'reduction-zh.png'))
    with page.expect_download() as dl: page.locator('#reduce-export').click()
    r=json.loads(Path(dl.value.path()).read_text());assert r['result']['finalVerified'] and r['result']['locallyMinimal'];assert r['result']['attempts']<=60
    (DEST/'reduction-evidence.json').write_text(json.dumps(r,ensure_ascii=False,indent=2))
    page.locator('#reduce-steps button').first.click();expect(page.locator('#reduce-input')).to_have_text('3\n4 -3 1\n');page.locator('#reduce-steps button').last.click()
    # Rerun the original suite after editing candidate; compare immutable archived snapshots.
    page.locator('#source').fill('const n=Number(readLine()); print(readLine().trim().split(/\\s+/).map(Number).slice(0,n).reduce((a,b)=>a+b,0));');page.locator('#run').click();expect(page.locator('#run')).to_be_enabled(timeout=20000);assert page.locator('#result-rows').inner_text().count('通过')==4
    page.locator('#project-save-report').click();page.locator('nav a[href="#projects"]').click();expect(page.locator('#project-title')).to_have_text('整数求和算法审计');assert page.locator('#artifact-list .artifact-row').count()==4
    page.locator('#compare-old').select_option(index=2);page.locator('#compare-new').select_option(index=1);expect(page.locator('#project-comparison')).to_contain_text('新增通过');assert page.locator('#project-comparison .metric strong').all_text_contents()==['2','0','2']
    page.evaluate('scrollTo(0,0)');page.screenshot(path=str(DEST/'projects-zh.png'),full_page=True)
    with page.expect_download() as dl: page.locator('#archive-export').click()
    archive=json.loads(Path(dl.value.path()).read_text());assert len(archive['projects'][0]['items'])==4
    (DEST/'example-project.json').write_text(json.dumps(archive,ensure_ascii=False,indent=2))
    page.locator('#project-name').fill('另一个项目');page.locator('#project-form button').click();expect(page.locator('#project-title')).to_have_text('另一个项目');assert page.locator('#artifact-list .artifact-row').count()==0
    page.locator('#active-project').select_option(archive['active']);assert page.locator('#artifact-list .artifact-row').count()==4
    page.once('dialog',lambda d:d.accept());page.locator('#archive-file').set_input_files({'name':'backup.json','mimeType':'application/json','buffer':json.dumps(archive).encode()});expect(page.locator('#project-count')).to_have_text('1/12');assert page.locator('#artifact-list .artifact-row').count()==4
    # Restore a stored suite without automatic execution.
    page.locator('#artifact-list .artifact-row').last.get_by_text('打开实验室').click()
    assert 'filter' in page.locator('#source').input_value();expect(page.locator('#run')).to_be_enabled()
    page.locator('nav a[href="#projects"]').click();page.locator('#language').select_option('en');expect(page.locator('#projects h1')).to_have_text('Your research projects');page.screenshot(path=str(DEST/'projects-en.png'),full_page=True)
    page.set_viewport_size({'width':390,'height':844});page.locator('#language').select_option('zh');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.screenshot(path=str(DEST/'projects-mobile.png'),full_page=True)
    assert not errors,errors;browser.close();print('PASS: real differential reduction, replay, linked graph, immutable project artifacts, same-suite regression, backup, project isolation, restore without execution, bilingual mobile')
