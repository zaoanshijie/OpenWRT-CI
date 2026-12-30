"""Import this project's SDK APK v3 pair locally, never execute package scripts."""
from pathlib import Path
import hashlib
import re
import struct
import zlib

ROOT = Path(__file__).resolve().parent
TARGETS = {'mediatek-filogic': ('aarch64_cortex-a53', 183), 'x86-64': ('x86_64', 62)}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read_blocks(path, arch, name, version):
    raw = path.read_bytes()
    check(raw.startswith(b'ADBd'), 'expected SDK deflate APK v3')
    data = zlib.decompress(raw[4:], -15)
    check(data.startswith(b'ADB.pckg'), 'not a package')
    # SDK stores the name and version as consecutive short strings.
    prefix = b''.join(bytes([len(v)]) + v.encode() for v in (name, version))
    check(data[20:].startswith(prefix), 'internal package name/version mismatch')
    pos = 8
    blocks = []
    while pos < len(data):
        header, = struct.unpack_from('<I', data, pos)
        kind, size = header >> 30, header & 0x3fffffff
        check(kind in (0, 1, 2) and size >= 4 and pos + size <= len(data), 'bad APK block')
        if kind == 0:
            check(pos == 8 and arch.encode() in data[pos:pos+size], 'wrong APK architecture')
        if kind == 2:
            check(size > 12, 'empty data block')
            blocks.append(data[pos+12:pos+size])
        pos += (size + 7) & ~7
    return blocks


def unpack(path, arch, machine):
    blocks = read_blocks(path, arch, 'socatd', path.stem[len('socatd-'):])
    # Only this known SDK layout; do not extract arbitrary paths from APK metadata.
    check(len(blocks) == 7, 'SDK layout changed, review before import')
    config, init, _, _, listing, keep, exe = blocks
    check(listing.splitlines() == [b'/etc/config/socatd', b'/etc/init.d/socatd',
          b'/lib/upgrade/keep.d/socatd', b'/usr/bin/socatd'], 'unexpected payload')
    check(exe.startswith(b'\x7fELF\x02\x01') and struct.unpack_from('<H', exe, 18)[0] == machine,
          'wrong ELF architecture')
    check(b'config socatd' in config and init.startswith(b'#!/bin/sh /etc/rc.common'), 'wrong service files')
    check(set(keep.splitlines()) == {b'/etc/config/socatd', b'/etc/socatd/config.json',
          b'/etc/socatd/rules.json', b'/etc/socatd/token'}, 'check keep.d')
    return (config, init, keep), exe


def main():
    files = {}
    common = version = None
    for folder, (arch, machine) in TARGETS.items():
        path, = (ROOT / folder).glob('socatd-*.apk')
        match = re.fullmatch(r'socatd-(\d+\.\d+\.\d+)-r(\d+)\.apk', path.name)
        check(match and version in (None, match.groups()), 'different or invalid APK versions')
        version = match.groups()
        service, exe = unpack(path, arch, machine)
        check(common in (None, service), 'service files differ between architectures')
        common = service
        files[folder + '.bin'] = exe
    files.update(zip(('socatd.config', 'socatd.init', 'socatd.keep'), common))
    out = ROOT / 'files'
    out.mkdir(exist_ok=True)
    for name, payload in files.items():
        (out / name).write_bytes(payload)
    (ROOT / 'sha256sums').write_bytes(''.join(f'{hashlib.sha256(v).hexdigest()}  files/{k}\n' for k, v in files.items()).encode())
    (ROOT / 'version.mk').write_bytes(('PKG_VERSION:=%s\nPKG_RELEASE:=%s\n' % version).encode())
    print('Verified both ELF targets and shared service files:', version)


if __name__ == '__main__':
    main()
