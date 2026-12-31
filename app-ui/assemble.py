# Builds android/app/src/main/assets/index.html from app.html + fonts.css + icons.js + fallback.js
# Paths are relative to this file, so it runs from any folder on Windows, macOS or Linux.
from pathlib import Path

UI = Path(__file__).resolve().parent
ROOT = UI.parent
OUT = ROOT / 'android' / 'app' / 'src' / 'main' / 'assets' / 'index.html'
WORK = ROOT / 'build' / 'work'


def read(p):
    return Path(p).read_text(encoding='utf-8')


s = read(UI / 'app.html')
s = (s.replace('/*FONTS*/', read(UI / 'fonts.css'))
      .replace('/*ICONS*/', read(UI / 'icons.js'))
      .replace('/*FALLBACK*/', read(UI / 'fallback.js')))
OUT.write_bytes(s.encode('utf-8'))

# The app's script on its own, for a syntax check (e.g. node --check build/work/app.js)
WORK.mkdir(parents=True, exist_ok=True)
a = s.index('<script>') + 8
b = s.rindex('</script>')
(WORK / 'app.js').write_bytes(s[a:b].encode('utf-8'))
print('wrote', OUT.relative_to(ROOT), len(s), 'chars')
