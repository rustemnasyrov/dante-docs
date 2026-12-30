#!/usr/bin/env python3
"""Сборка папки dist/ с пятью готовыми документами:
  Быстрый_старт.html (автономный, картинки внутри), Быстрый_старт.pdf,
  Интерактивная_справка.html, Руководство_пользователя_DC2.pdf,
  Руководство_Dante_stats_monitor.pdf.
Запуск: python3 tools/build_dist.py   (нужны pandoc, Google Chrome, pymupdf, pillow)
"""
import base64, re, subprocess, sys, tempfile
from paths import DC2, DIST, TOOLS, CHROME

DIST.mkdir(exist_ok=True)

# 1. Быстрый старт: встраиваем картинки, печатаем PDF
src = (DC2 / "quick-start.html").read_text()
def inline(m):
    data = (DC2 / m.group(1)).read_bytes()
    return 'src="data:image/jpeg;base64,' + base64.b64encode(data).decode() + '"'
html = re.sub(r'src="(\.\./\.\./data/[^"]+\.jpe?g)"', inline, src)
qs_html = DIST / "Быстрый_старт.html"
qs_html.write_text(html)
with tempfile.TemporaryDirectory() as td:
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={td}/chrome",
                    f"--print-to-pdf={DIST / 'Быстрый_старт.pdf'}", f"file://{qs_html}"], check=True, capture_output=True)
print(qs_html, round(qs_html.stat().st_size / 1e6, 2), "MB")

# 2. Интерактивная справка и PDF обоих руководств
subprocess.run([sys.executable, str(TOOLS / "build_help.py")], check=True)
subprocess.run([sys.executable, str(TOOLS / "build_manual_pdf.py")], check=True)
subprocess.run([sys.executable, str(TOOLS / "build_stats_monitor_pdf.py")], check=True)
for f in sorted(DIST.iterdir()):
    print(f"{f.stat().st_size/1e6:6.2f} MB  {f.name}")
