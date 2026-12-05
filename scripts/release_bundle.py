"""Build the integration ZIP and report metadata from one supported environment."""

import argparse
import csv
from importlib.metadata import distribution
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = 'thermotwin'
COMPONENT = ROOT / 'custom_components' / DOMAIN


def bundle(target):
    with NamedTemporaryFile(dir=target.parent, delete=False) as handle:
        temporary = Path(handle.name)
    try:
        with ZipFile(temporary, 'w') as archive:
            for name in ('LICENSE', 'LICENSE_SCOPE.md'):
                member = ZipInfo(f'custom_components/{DOMAIN}/{name}')
                member.create_system = 3
                member.external_attr = 0o100644 << 16
                archive.writestr(member, (ROOT / name).read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)
            for path in sorted(COMPONENT.rglob('*')):
                relative = path.relative_to(COMPONENT)
                if path.is_symlink():
                    raise ValueError(f'Symbolischer Link im Integrationspaket: {relative}')
                if not path.is_file() or any(p.startswith('.') or p == '__pycache__' for p in relative.parts):
                    continue
                if not (path.suffix == '.py' or str(relative) in {'manifest.json','strings.json','services.yaml'}
                        or relative.parts[0] == 'frontend' and path.suffix == '.js'
                        or relative.parts[0] == 'translations' and path.suffix == '.json'):
                    continue
                member = ZipInfo(f'custom_components/{DOMAIN}/{relative.as_posix()}')
                member.create_system = 3
                member.external_attr = 0o100644 << 16
                archive.writestr(member, path.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)


def licenses(lockfile, target):
    with target.open('w', newline='', encoding='utf-8') as output:
        rows = csv.writer(output)
        rows.writerow(('package', 'version', 'declared_license', 'installed_license_files'))
        for name, version in re.findall(r'^([\w.-]+)==([^\s;]+)', lockfile.read_text(), re.M):
            dist = distribution(name)
            if dist.version != version:
                raise ValueError(f'Abweichende Installation: {name}')
            meta = dist.metadata
            declared = meta.get('License-Expression') or ' / '.join(c.split(' :: ')[-1] for c in
                meta.get_all('Classifier', []) if c.startswith('License ::') and c != 'License :: OSI Approved')
            if not declared:
                short = (meta.get('License') or '').strip().splitlines()
                declared = short[0][:180] if short else 'nicht angegeben'
            files = [str(p) for p in dist.files or [] if 'license' in p.name.lower() or p.name.lower() == 'copying']
            rows.writerow((name, version, declared, ' | '.join(files)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--requirements', type=Path, required=True)
    args = parser.parse_args()
    args.directory.mkdir(parents=True, exist_ok=True)
    version = json.loads((COMPONENT / 'manifest.json').read_text())['version']
    bundle(args.directory / f'{DOMAIN}-{version}.zip')
    licenses(args.requirements, args.directory / 'python-lizenzen.csv')


if __name__ == '__main__':
    main()
