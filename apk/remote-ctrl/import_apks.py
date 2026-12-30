"""Import trusted remote-ctrl-server APKs locally without running them."""
from pathlib import Path
from hashlib import sha256
import re
import runpy
import struct

ROOT = Path(__file__).resolve().parent
sdk = runpy.run_path(str(ROOT.parent / 'socatd' / 'import_apks.py'))
check = sdk['check']
NAME = 'remote-ctrl-server'

# On-device only: using the unmodified installer would embed a shared placeholder.
PREPARE = b'''\tif [ ! -e "$CONFIG" ]; then
\t\t(
\t\t\tumask 077
\t\t\tsecret="$(cat /proc/sys/kernel/random/uuid)$(cat /proc/sys/kernel/random/uuid)"
\t\t\t[ "${#secret}" -eq 72 ] || exit 1
\t\t\ttmp=$(mktemp "${CONFIG}.XXXXXX") || exit 1
\t\t\ttrap 'rm -f "$tmp"' EXIT
\t\t\tprintf '{"secret":"%s","group":"239.192.66.88","port":46688,"interface":"br-lan","http_port":8787,"bemfa":{"enabled":false}}\\n' "$secret" > "$tmp" || exit 1
\t\t\tln "$tmp" "$CONFIG" || exit 1
\t\t) || return 1
\tfi
\t[ -s "$CONFIG" ] && chmod 600 "$CONFIG" || return 1
'''


def main():
    files = {}
    version = common = None
    for target, (arch, machine) in sdk['TARGETS'].items():
        path, = (ROOT / target).glob('*.apk')
        m = re.fullmatch(NAME + r'-(\d+\.\d+\.\d+)-r(\d+)_' + arch + r'\.apk', path.name)
        check(m and version in (None, m.groups()), 'wrong server APK or inconsistent version')
        version = m.groups()
        init, keep, elf = sdk['read_blocks'](path, arch, NAME, '%s-r%s' % version)
        check(elf.startswith(b'\x7fELF\x02\x01') and struct.unpack_from('<H', elf, 18)[0] == machine, 'wrong ELF target')
        check(common in (None, (init, keep)), 'server service files differ')
        common = init, keep
        files[target + '.bin'] = elf
    anchor = b'\tprocd_open_instance\n'
    check(init.count(anchor) == 1 and b'CONFIG=/etc/remote_ctrl/config.json\n' in init and
          b'/usr/bin/remote-ctrl-server run --config "$CONFIG"' in init, 'review changed init script')
    check({x for x in keep.splitlines() if x and not x.startswith(b'#')} ==
          {b'/etc/remote_ctrl/config.json', b'/etc/remote_ctrl/machine-id'}, 'review changed keep list')
    files[NAME + '.init'] = init.replace(anchor, PREPARE + anchor)
    files[NAME + '.keep'] = keep
    out = ROOT / 'files'
    out.mkdir(exist_ok=True)
    for key, val in files.items():
        (out / key).write_bytes(val)
    (ROOT / 'version.mk').write_bytes(('PKG_VERSION:=%s\nPKG_RELEASE:=%s\n' % version).encode())
    (ROOT / 'sha256sums').write_bytes(''.join(f'{sha256(v).hexdigest()}  files/{k}\n' for k, v in files.items()).encode())
    print(NAME, version, 'both ELF targets and keep.d verified')


if __name__ == '__main__':
    main()
