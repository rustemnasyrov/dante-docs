#!/usr/bin/env python3
"""Собирает автономные памятки, справку и руководства из файлов репозитория."""
import base64
import mimetypes
import re
import subprocess
import sys
import tempfile
from paths import DC2, COACH, DIST, TOOLS, CHROME


def quick_start(folder, name):
    def inline(match):
        path = folder / match.group(1)
        mime = mimetypes.guess_type(path.name)[0]
        data = base64.b64encode(path.read_bytes()).decode()
        return f'src="data:{mime};base64,{data}"'

    src = (folder / "quick-start.html").read_text()
    html = re.sub(r'src="(\.\./\.\./data/[^"]+)"', inline, src)
    target = DIST / f"{name}.html"
    target.write_text(html)
    with tempfile.TemporaryDirectory() as td:
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={td}/chrome", f"--print-to-pdf={DIST / (name + '.pdf')}",
                        target.as_uri()], check=True, capture_output=True)


if __name__ == "__main__":
    DIST.mkdir(exist_ok=True)
    quick_start(DC2, "Быстрый_старт")
    quick_start(COACH, "Памятка_Dante_Coach")
    for script in ("build_help.py", "build_guide.py", "build_manual_pdf.py", "build_coach_pdf.py"):
        subprocess.run([sys.executable, str(TOOLS / script)], check=True)
