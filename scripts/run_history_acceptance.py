"""Acceptance of two externally supplied run records in a real HTTP-origin browser.
Usage: python scripts/run_history_acceptance.py baseline.json candidate.json
No training or imported code execution; both records are imported as historical evidence.
"""
import functools, json, os, sys, threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
if len(sys.argv)!=3:
    raise SystemExit("Supply two fa-notebook-run-1 JSON paths")
paths=[Path(s).resolve() for s in sys.argv[1:]]
records=[json.loads(p.read_text()) for p in paths]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT/'website')))
threading.Thread(target=server.serve_forever,daemon=True).start()
try:
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox'])
        page=b.new_page(viewport={'width':1440,'height':1000},accept_downloads=True)
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(f'http://127.0.0.1:{server.server_port}/studio/#projects')
        page.locator('#language').select_option('en')
        page.locator('#project-name').fill('Frozen evidence acceptance')
        page.locator('#project-form button').click()
        for i,path in enumerate(paths,1):
            page.locator('#artifact-file').set_input_files(str(path))
            expect(page.locator('#artifact-list .artifact-row')).to_have_count(i)
        page.reload()
        expect(page.locator('#artifact-list .artifact-row')).to_have_count(2)
        items=page.evaluate("JSON.parse(localStorage.getItem('failureatlas.projects.v1')).projects[0].items")
        assert len(items)==2 and all(x['kind']=='notebook-run' for x in items)
        assert items[1]['data']==records[0] and items[0]['data']==records[1]
        for item,record in [(items[1],records[0]),(items[0],records[1])]:
            page.locator('#artifact-list .artifact-row').filter(has_text=item['name']).get_by_text('Compare runs',exact=True).click()
            expect(page.locator('#nb-inspect-run')).to_have_value(item['id'])
            for e in record['entries']:
                if e['observation'] and e['observation']['stdout']:
                    expect(page.locator('#nb-run-inspection')).to_contain_text(e['observation']['stdout'].strip(),use_inner_text=False)
            page.locator('nav a[href="#projects"]').click()
        page.locator('nav a[href="#notebook"]').click()
        if page.locator('#nb-run-baseline').input_value()!=items[1]['id']:
            page.get_by_text('Swap baseline and candidate',exact=True).click()
        expect(page.locator('#nb-run-baseline')).to_have_value(items[1]['id'])
        expect(page.locator('#nb-run-candidate')).to_have_value(items[0]['id'])
        with page.expect_download() as dl:
            page.locator('#nb-export-comparison').click()
        report=json.loads(Path(dl.value.path()).read_text())
        first={e['id']:e for e in records[0]['entries']}
        second={e['id']:e for e in records[1]['entries']}
        for row in report['rows']:
            for m in row.get('numericPairs',[]):
                x=json.loads(first[row['id']]['observation']['stdout'])[m['key']]
                y=json.loads(second[row['id']]['observation']['stdout'])[m['key']]
                assert m['before']==x and m['after']==y and abs(m['delta']-(y-x))<1e-10
        if not any(row.get('numericPairs') for row in report['rows']):
            raise AssertionError('No paired numeric output fields found')
        print(json.dumps(report,ensure_ascii=False,indent=2))
        assert not errors,errors
        b.close()
        print('PASS: imported frozen records survive reload, separately reopen and compare numeric fields; no code executed')
finally:
    server.shutdown();server.server_close()
