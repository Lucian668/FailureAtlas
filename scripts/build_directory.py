"""Build a bilingual searchable experiment index from the graph's reviewed metadata."""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1] / 'website'
graph = json.loads((ROOT/'graph/graph.json').read_text())
nodes = {n['id']: n for n in graph['nodes']}
entries = []
for n in graph['nodes']:
    if n['kind'] != 'experiment':
        continue
    # Graph links are relative to website/graph; directory links are relative to website/.
    href = n['href'].removeprefix('../')
    if not n['href'].startswith('../') or href.startswith(('/', '../')) or ':' in href:
        raise ValueError(f'Unexpected directory link: {n["href"]}')
    e = {k:n[k] for k in ('id','title','description','domain','evidence')}
    e['href'] = href
    e['mechanisms'] = [nodes[x['target']]['title'] for x in graph['edges'] if x['source']==n['id'] and x['relation']=='illustrates']
    entries.append(e)
source = '// Generated from graph/graph.json by scripts/build_directory.py.\nwindow.FADirectory = '+json.dumps(entries,ensure_ascii=False,separators=(',',':'))+';\n'
p = ROOT/'assets/directory.js'
if '--check' in sys.argv:
    if p.read_text()!=source: raise SystemExit('Stale experiment directory')
else:
    p.write_text(source)
print(f'{len(entries)} indexed experiments')
