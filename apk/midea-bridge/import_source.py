"""Snapshot only committed bridge runtime files; never copy the working tree."""
import argparse
import hashlib
import io
import subprocess
import tarfile
from pathlib import Path

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('repo', type=Path)
parser.add_argument('--release', type=int, default=1)
args = parser.parse_args()


def git(*cmd):
    return subprocess.check_output(['git', '-C', str(args.repo), *cmd])


sha, date = git('log', '-1', '--format=%H %cs').decode().split()
data = git('archive', '--format=tar.gz', sha, 'bridge.py', 'LICENSE', 'midealan/LICENSE', ':(glob)midealan/**/*.py')
with tarfile.open(fileobj=io.BytesIO(data)) as tar:
    for name in ('bridge.py', 'LICENSE', 'midealan/LICENSE', 'midealan/devices/ac/__init__.py'):
        tar.getmember(name)
    for item in tar:
        if item.isdir():
            continue
        if not item.isfile() or not item.name.endswith(('.py', 'LICENSE')):
            raise ValueError(item.name)
        if item.name.endswith('.py'):
            compile(tar.extractfile(item).read(), item.name, 'exec')
(root / 'files/runtime.tar.gz').write_bytes(data)
(root / 'version.mk').write_text(f'# zaoanshijie/midea-bridge {sha}\nPKG_VERSION:={date.replace("-", "")}\nPKG_RELEASE:={args.release}\n', newline='\n')
paths = ['version.mk', 'files/runtime.tar.gz', 'files/config.example.json', 'files/midea-bridge.init', 'files/midea-bridge.keep']
(root / 'sha256sums').write_text(''.join(f'{hashlib.sha256((root / p).read_bytes()).hexdigest()}  {p}\n' for p in paths), newline='\n')
print(sha, len(data))
