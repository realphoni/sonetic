"""Build a reproducible installable skill archive, without repository-only files."""
from pathlib import Path
import hashlib
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def build():
    version = (ROOT/'VERSION').read_text().strip()
    if not re.fullmatch(r'[0-9A-Za-z.-]+', version):
        raise ValueError('VERSION contains unsupported filename characters')
    files = [ROOT/'SKILL.md', ROOT/'LICENSE', ROOT/'VERSION']
    for folder in ['agents', 'references', 'scripts', 'assets']:
        files += [p for p in (ROOT/folder).rglob('*') if p.is_file()
                  and '__pycache__' not in p.parts and p.suffix not in ['.pyc', '.pyo']]
    for name in ['requirements.txt']:
        if (ROOT/name).is_file():
            files.append(ROOT/name)
    dest = ROOT/'dist'
    dest.mkdir(exist_ok=True)
    path = dest/f'sonetic-{version}.zip'
    with zipfile.ZipFile(path, 'w', compression=zipfile.ZIP_DEFLATED) as z:
        for file in sorted(files):
            info = zipfile.ZipInfo('sonetic/'+file.relative_to(ROOT).as_posix(),
                                   date_time=(2026,12,17,0,0,0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            z.writestr(info, file.read_bytes())
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    path.with_suffix('.zip.sha256').write_text(f'{sha}  {path.name}\n', encoding='utf-8')
    print(f'{path.name}: {len(files)} files; SHA-256 {sha}')
    return path


if __name__ == '__main__':
    build()
