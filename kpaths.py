# Shared paths for Kharcha's test and docs scripts, so they run on Windows, macOS or Linux.
#   ROOT       repo root
#   INDEX_URL  file:// URL of the built app (run app-ui/assemble.py first)
#   work(n)    build/work/<n>, created if missing (all generated files go there; build/ is git-ignored)
#   LOGO       the AS logo used in the PDFs and video
#   CHROME     Chrome/Chromium to use: env CHROME, else None (Playwright's own Chromium)
#   font(f)    path of an installed font file, e.g. font('Poppins-Medium.ttf'); env FONTS_DIR is searched first
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INDEX = ROOT / 'android' / 'app' / 'src' / 'main' / 'assets' / 'index.html'
INDEX_URL = INDEX.as_uri()
LOGO = ROOT / 'android' / 'app' / 'src' / 'main' / 'assets' / 'img' / 'as-logo.jpg'
CHROME = os.environ.get('CHROME') or None


def work(name):
    d = ROOT / 'build' / 'work' / name
    d.mkdir(parents=True, exist_ok=True)
    return d


def font(filename):
    dirs = [os.environ.get('FONTS_DIR'),
            os.path.join(os.environ.get('WINDIR', 'C:/Windows'), 'Fonts'),
            os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Microsoft', 'Windows', 'Fonts'),
            '/usr/share/fonts', '/usr/local/share/fonts', os.path.expanduser('~/Library/Fonts'), '/Library/Fonts']
    for d in dirs:
        if d and os.path.isdir(d):
            for p in Path(d).rglob(filename):
                return str(p)
    raise FileNotFoundError(f'Font {filename} not found - install it or set FONTS_DIR')
