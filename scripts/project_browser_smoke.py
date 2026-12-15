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
    # Route the exact offline fixture through a trustworthy HTTPS origin.
    # about:blank + set_content does not expose SubtleCrypto in Chromium.
    page.route('https://failureatlas.test/studio/',lambda route:route.fulfill(status=200,content_type='text/html; charset=utf-8',body=html))
    page.goto('https://failureatlas.test/studio/',wait_until='domcontentloaded')
    assert page.evaluate('window.isSecureContext && !!crypto.subtle'), 'Evidence export requires a real secure-context WebCrypto implementation'
    page.locator('#language').select_option('zh')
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
    # Research ledger: retrospective protocol, explicit unknown, linked evidence, backup.
    page.locator('#decision-panel > summary').click()
    page.locator('#protocol-timing').select_option('retrospective')
    page.locator('#protocol-question').fill('Does the original failure repeat?')
    page.locator('#protocol-cohort').fill('Frozen synthetic integer-list test suite')
    page.locator('#protocol-a').fill('Candidate ignores negative values')
    page.locator('#protocol-b').fill('Reference implementation disagrees for another reason')
    page.locator('#protocol-criteria').fill('Replayed witness\nIndependent replication')
    page.locator('#protocol-save').click()
    expect(page.locator('#decision-criteria .decision-criterion')).to_have_count(2)
    page.locator('#criterion-status-0').select_option('pass')
    page.locator('#criterion-reason-0').fill('Archived reduction replay')
    page.locator('#decision-criteria .decision-refs').first.locator('summary').click()
    page.locator('#decision-criteria .decision-refs').first.get_by_text('Reduced witness',exact=False).first.click()
    page.locator('#criterion-reason-1').fill('No independent replication')
    page.locator('#decision-rationale').fill('Archive the limited observation')
    page.locator('#decision-verdict').select_option('continue')
    page.locator('#decision-save').click()
    expect(page.locator('#decision-history .decision-record')).to_have_count(0)
    page.locator('#decision-verdict').select_option('archive')
    page.locator('#decision-save').click()
    expect(page.locator('#decision-history .decision-record')).to_have_count(1)
    page.locator('#decision-history .decision-record summary').click()
    expect(page.locator('#decision-history')).to_contain_text('Unknown')
    with page.expect_download() as dl: page.locator('#archive-export').click()
    ledger=json.loads(Path(dl.value.path()).read_text())
    items=ledger['projects'][0]['items']
    decision=next(a for a in items if a['kind']=='decision')
    assert decision['data']['verdict']=='archive' and decision['data']['assessments'][1]['status']=='unknown'
    assert len(decision['data']['assessments'][0]['evidence'])==1
    page.once('dialog',lambda d:d.accept());page.locator('#archive-file').set_input_files({'name':'ledger.json','mimeType':'application/json','buffer':json.dumps(ledger).encode()})
    expect(page.locator('#decision-history .decision-record')).to_have_count(1)
    page.screenshot(path=str(DEST/'research-ledger-en.png'),full_page=True)
    # Portable project export: verify exact digest, reject a changed artifact, import without overwriting.
    page.locator('#package-panel > summary').click()
    with page.expect_download() as dl: page.locator('#package-export').click()
    package=json.loads(Path(dl.value.path()).read_text())
    assert package['schema']=='fa-evidence-package-1' and len(package['manifest'])==6
    assert package['project']==ledger['projects'][0]
    with page.expect_download() as dl: page.locator('#package-summary').click()
    assert package['sha256'] in Path(dl.value.path()).read_text()
    bad=json.loads(json.dumps(package));bad['project']['name']='Changed'
    page.locator('#package-file').set_input_files({'name':'tampered.json','mimeType':'application/json','buffer':json.dumps(bad).encode()})
    expect(page.locator('#package-upload')).to_be_enabled()
    expect(page.locator('#package-import')).to_be_disabled()
    page.locator('#package-file').set_input_files({'name':'evidence.json','mimeType':'application/json','buffer':json.dumps(package).encode()})
    expect(page.locator('#package-import')).to_be_enabled()
    expect(page.locator('#package-preview')).to_contain_text(package['sha256'])
    page.locator('#package-import').click();expect(page.locator('#project-count')).to_have_text('2/12')
    expect(page.locator('#artifact-list .artifact-row')).to_have_count(6)
    expect(page.locator('#decision-history .decision-record')).to_have_count(1)
    with page.expect_download() as dl: page.locator('#archive-export').click()
    restored=json.loads(Path(dl.value.path()).read_text());assert restored['projects'][0]==ledger['projects'][0]
    assert restored['projects'][1]['items']==ledger['projects'][0]['items']
    assert restored['projects'][1]['id']!=ledger['projects'][0]['id']
    page.screenshot(path=str(DEST/'portable-evidence-en.png'),full_page=True)
    # Cockpit is a read-only view of archived decisions, not a scientific score.
    expect(page.locator('#project-cockpit .cockpit-metric strong')).to_have_text(['1','2','1','2'])
    expect(page.locator('#project-cockpit .cockpit-question')).to_have_text('Does the original failure repeat?')
    expect(page.locator('#cockpit-review .cockpit-status')).to_have_text(['Pass','Unknown'])
    expect(page.locator('#cockpit-next h3')).to_have_text('Archived / stopped')
    expect(page.locator('#project-cockpit .cockpit-run')).to_have_count(2)
    page.locator('#cockpit-next').get_by_text('View recorded decision',exact=True).click()
    assert page.locator('#decision-panel').evaluate('e=>e.open')
    assert page.locator('#decision-history .decision-record').evaluate('e=>e.open')
    page.locator('#cockpit-review .cockpit-links button').first.click()
    assert page.evaluate('document.activeElement.closest(".artifact-row") !== null')
    page.locator('#project-name').fill('Empty cockpit');page.locator('#project-form button').click()
    expect(page.locator('#cockpit-next h3')).to_have_text('Define the research protocol')
    expect(page.locator('#project-cockpit .cockpit-metric strong')).to_have_text(['0','0','0','0'])
    expect(page.locator('#cockpit-picker-wrap')).to_be_hidden()
    page.locator('#active-project').select_option(restored['projects'][1]['id'])
    expect(page.locator('#cockpit-review .cockpit-status')).to_have_text(['Pass','Unknown'])
    page.locator('#project-cockpit').scroll_into_view_if_needed()
    page.screenshot(path=str(DEST/'cockpit-en.png'),full_page=True)


    # Stage 33: graph follows the actual recorded review, not inferred hypothesis support.
    page.locator('#project-cockpit').get_by_text('Evidence graph',exact=True).click()
    expect(page.locator('#evidence-graph-panel')).to_have_attribute('open','')
    graph=page.locator('#evidence-graph-panel')
    expect(graph.locator('.eg-node')).to_have_count(7)
    expect(graph.locator('.eg-edge')).to_have_count(7)
    expect(graph.locator('.eg-node[data-status=pass]')).to_have_count(1)
    expect(graph.locator('.eg-node[data-status=unknown]')).to_have_count(1)
    graph.get_by_role('combobox',name='Inspect node').select_option('asset:'+decision['data']['assessments'][0]['evidence'][0])
    expect(graph.locator('.eg-node.selected')).to_have_count(1)
    expect(graph.locator('#eg-inspector')).to_contain_text('Cites evidence')
    graph.locator('#eg-inspector').get_by_text('Open archived asset',exact=True).click()
    assert page.evaluate('document.activeElement.closest(".artifact-row") !== null')
    with page.expect_download() as dl:graph.get_by_text('Export graph JSON',exact=True).click()
    exported=json.loads(Path(dl.value.path()).read_text())
    assert exported['schema']=='fa-evidence-graph-1' and len(exported['nodes'])==7 and len(exported['edges'])==7
    assert exported['counts']['pass']==1 and exported['counts']['unknown']==1
    assert not any(e['relation']=='cited-evidence' and e['to'].startswith('hypothesis:') for e in exported['edges'])
    graph.get_by_role('combobox',name='Graph scope').select_option('all')
    expect(graph.locator('.eg-node')).to_have_count(10)
    graph.get_by_role('combobox',name='Graph scope').select_option('review')
    page.locator('#active-project').select_option(restored['projects'][0]['id'])
    expect(graph.locator('.eg-node')).to_have_count(7)
    page.locator('#active-project').select_option(restored['projects'][1]['id'])
    expect(graph.locator('.eg-node')).to_have_count(7)
    graph.scroll_into_view_if_needed()
    graph.screenshot(path=str(DEST/'evidence-graph-en.png'))
    page.set_viewport_size({'width':390,'height':844});page.locator('#language').select_option('zh');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.screenshot(path=str(DEST/'projects-mobile.png'),full_page=True)
    assert not errors,errors;browser.close();print('PASS: real differential reduction, replay, linked graph, immutable project artifacts, same-suite regression, backup, project isolation, restore without execution, bilingual mobile')
