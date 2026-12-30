import json, base64, io
from PIL import Image
from paths import DC2, SCREENS, DIST, TEMPLATES

d = json.loads((DC2 / "hotspots.json").read_text())
tours = json.loads((DC2 / "tours.json").read_text())
imgs = {}
for s in d["screens"]:
    # в справке экран показывается не шире 440 px: уменьшаем до 480×819 и сжимаем, чтобы файл быстрее грузился
    im = Image.open(SCREENS / s["img"]).convert("RGB").resize((480, 819), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=70, optimize=True, progressive=True)
    imgs[s["img"]] = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
t = (TEMPLATES / "help.html").read_text()
t = t.replace("__DATA__", json.dumps(d, ensure_ascii=False)).replace("__IMAGES__", json.dumps(imgs)).replace("__TOURS__", json.dumps(tours, ensure_ascii=False))
DIST.mkdir(exist_ok=True)
out = DIST / "Интерактивная_справка.html"
out.write_text(t)
print(out, round(out.stat().st_size/1e6, 2), "MB")
