"""Пути к исходникам, материалам и результатам сборки Dante."""
import os
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
SRC = ROOT / "src"
DC2 = SRC / "dc2"
MONITOR = SRC / "stats-monitor"
TEMPLATES = SRC / "templates"
DATA = ROOT / "data"
PANEL = DATA / "dc2"
SCREENS = PANEL / "screenshots"
PHOTOS = PANEL / "photos"
TRANSCRIPTS = PANEL / "transcripts"
VIDEO = PANEL / "videos" / "VID_20261021_175126.mp4"
DIST = ROOT / "dist"
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")


def pdf_workspace(tmp, manual):
    """Повторяем структуру src/ и data/ для относительных ссылок из Markdown."""
    work = Path(tmp) / manual.parent.relative_to(ROOT)
    work.mkdir(parents=True)
    (Path(tmp) / "data").symlink_to(DATA, target_is_directory=True)
    return work
