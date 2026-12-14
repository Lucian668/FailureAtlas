"""Fingerprint Studio's local entry assets for immutable Pages releases."""
from hashlib import sha256
from pathlib import Path
import re


def version_assets(root: Path) -> str:
    root = root.resolve()
    entry = root / 'studio' / 'index.html'
    html = entry.read_text(encoding='utf-8')
    hashes = []

    def replace(match):
        relative = match[2]
        source = (entry.parent / relative).resolve()
        if not source.is_relative_to(root):
            raise ValueError(f'Asset outside website: {relative}')
        content = source.read_bytes()
        digest = sha256(content).hexdigest()[:16]
        target = source.with_name(f'{source.stem}.{digest}{source.suffix}')
        if target.exists() and target.read_bytes() != content:
            raise ValueError(f'Fingerprint collision: {target}')
        target.write_bytes(content)
        hashes.append(f'{relative}:{digest}')
        return match[1] + str(Path(relative).with_name(target.name)) + '"'

    if 'data-studio-build=' in html:
        raise ValueError('Run on a fresh website build, not a previously fingerprinted page')
    html = re.sub(r'(<(?:script src|link rel="stylesheet" href)=")([^" ]+)"', replace, html)
    if len(hashes) < 10:
        raise ValueError('Studio entry assets missing')
    build = sha256((html + '\n'.join(hashes)).encode()).hexdigest()[:16]
    entry.write_text(html.replace('<html lang="en">', f'<html lang="en" data-studio-build="{build}">', 1), encoding='utf-8')
    return build


if __name__ == '__main__':
    print('Studio build:', version_assets(Path(__file__).resolve().parents[1] / 'website'))
