"""Inline same-origin site assets for offline browser tests (not HTTP verification)."""
from pathlib import Path
import re

def inline_page(path):
    path=Path(path)
    html=path.read_text()
    html=re.sub(r'<link rel="stylesheet" href="([^"]+)">',lambda m:'<style>'+(path.parent/m[1]).read_text()+'</style>',html)
    # All scripts are either at the end of body, or deferred at the end of body.
    html=re.sub(r'<script src="([^"]+)"(?: defer)?></script>',lambda m:'<script>'+(path.parent/m[1]).read_text().replace('</script>','<\\/script>')+'</script>',html)
    return html

def inject_fetch(html,fixture):
    return re.sub(r'(<body\b[^>]*>)',lambda m:m[1]+'<script>window.fetch=async()=>({ok:true,json:async()=>('+fixture+')});</script>',html,count=1)
