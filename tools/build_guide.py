"""Сборка автономной справки с подсказками на снимках DC2-V и Coach."""
import base64
import json
import re
from paths import DATA, DIST, SCREENS, TEMPLATES

html = (TEMPLATES / 'guide.html').read_text()
images = {}
for key in re.findall(r"^\['([\w-]+)',", html, re.M):
    folder = SCREENS / 'vertical' if key[0].isdigit() else DATA / 'dante-coach/screenshots'
    raw = (folder / (key + '.png')).read_bytes()
    images[key] = 'data:image/png;base64,' + base64.b64encode(raw).decode()
assert images
DIST.mkdir(exist_ok=True)
(DIST / 'Подсказки.html').write_text(html.replace('__IMAGES__', json.dumps(images)))
