# bump_version.py - Single source of truth version sync from core/config.py
import glob, os, re, sys
from datetime import datetime

CFG_PATH = os.path.join('core', 'config.py')

def bump_config_version():
    with open(CFG_PATH, 'r', encoding='utf-8') as f:
        src = f.read().replace('\r\n', '\n')
    m = re.search(r"^SCRIPT_VER\s*=\s*'([^']+)'", src, re.M)
    if not m:
        raise RuntimeError('SCRIPT_VER not found in core/config.py')
    parts = m.group(1).split('.')
    parts[-1] = str(int(parts[-1]) + 1)
    new_ver = '.'.join(parts)
    now_str = datetime.now().strftime('%d.%m.%Y %H:%M')
    src = re.sub(r"^(SCRIPT_VER\s*=\s*)'[^']+'", f"\\g<1>'{new_ver}'", src, count=1, flags=re.M)
    src = re.sub(r"^(BUILD_DATE\s*=\s*)'[^']+'", f"\\g<1>'{now_str}'", src, count=1, flags=re.M)
    with open(CFG_PATH, 'w', encoding='utf-8', newline='\n') as f:
        f.write(src)
    print(f'[BUMP] {CFG_PATH} -> SCRIPT_VER={new_ver}, BUILD_DATE={now_str}')

def read_version():
    with open(CFG_PATH, 'r', encoding='utf-8') as f:
        src = f.read()
    m_ver = re.search(r"^SCRIPT_VER\s*=\s*'([^']+)'", src, re.M)
    m_dt = re.search(r"^BUILD_DATE\s*=\s*'([^']+)'", src, re.M)
    if not m_ver:
        raise RuntimeError('SCRIPT_VER not found in core/config.py')
    ver = m_ver.group(1)
    dt = m_dt.group(1) if m_dt else ''
    parts = ver.split('.')
    short = f'{parts[0]}.{parts[1]}' if len(parts) >= 2 else ver
    quad = '.'.join((parts + ['0', '0', '0'])[:4])
    return ver, short, quad, dt

def sync_file(fp, rules, check_yaml=False):
    if not os.path.isfile(fp):
        return 'MISSING'
    with open(fp, 'rb') as fb:
        raw = fb.read()
    if raw.startswith(b'\xef\xbb\xbf'):
        raw = raw[3:]
    orig = raw.decode('utf-8').replace('\r\n', '\n')
    txt = orig
    for pat, repl in rules:
        txt = re.sub(pat, repl, txt, flags=re.M)
    if check_yaml:
        if not txt.startswith('name:'):
            raise RuntimeError(f'{fp}: first line must start with name: without indent')
        if 'action-gh-release' not in txt:
            print(f'[WARN] {fp}: Publish GitHub Release step not found')
    if txt != orig or raw != orig.encode('utf-8'):
        with open(fp, 'w', encoding='utf-8', newline='\n') as f:
            f.write(txt)
        return 'UPDATED'
    return 'OK'

def main():
    if '--bump' in sys.argv[1:]:
        bump_config_version()
    ver, short, quad, dt = read_version()
    print(f'Source core/config.py -> SCRIPT_VER={ver}, BUILD_DATE={dt}, quad={quad}')
    targets = [(os.path.join('packaging', 'windows_user_setup.iss'), [
        (r'^(#define\s+MyAppVersion\s+)"[^"]+"', f'\\g<1>"{ver}"'),
        (r'^(AppVersion=).*$', f'\\g<1>{ver}'),
        (r'^(VersionInfoVersion=).*$', f'\\g<1>{quad}'),
    ], False)]
    for spec in sorted(glob.glob('*.spec')):
        targets.append((spec, [(r"(version\s*=\s*)'[^']+'", f"\\g<1>'{ver}'")], False))
    wf_rules = [
        (r'(--file-version=)[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+', f'\\g<1>{quad}'),
        (r'(--product-version=)[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+', f'\\g<1>{quad}'),
        (r'(/DAppVersion=)[0-9]+\.[0-9]+(?:\.[0-9]+)?', f'\\g<1>{short}'),
    ]
    for wf in sorted(glob.glob(os.path.join('.github', 'workflows', '*.yml'))):
        targets.append((wf, wf_rules, True))
    for idx, (fp, rules, is_yml) in enumerate(targets, 1):
        st = sync_file(fp, rules, check_yaml=is_yml)
        print(f'[{idx}/{len(targets)}] {fp}: {st}')

if __name__ == '__main__':
    main()
