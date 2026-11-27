"""Build experiment/docs/slides.pdf from the slide deck: one 1920x1080 page per slide, speaker notes left out.

The deck lives as a claude.ai artifact (https://claude.ai/artifact/H2BpEn169DKwPUQXd6YqQN); experiment/docs/deck/
is a snapshot of its files (artifact version 1795737167-2825). Refresh that folder before rebuilding if the deck
changes. Needs Google Chrome (headless print to PDF); nothing to install.
    python3 -I experiment/docs/make_slides_pdf.py <repo root>
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
DECK = ROOT / "experiment/docs/deck"
OUT = ROOT / "experiment/docs/slides.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

deck = json.loads((DECK / "deck.json").read_text())
fonts = sorted({f["href"] for f in deck["faces"].values()})
slides = [(DECK / "slides" / f"{name}.html").read_text() for name in deck["order"]]

# The deck type supplies the slide frame and table styles; these rules stand in for them in print.
frame = """
@page { size: 1920px 1080px; margin: 0; }
html, body { margin: 0; padding: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
section { width: 1920px; height: 1080px; overflow: hidden; page-break-after: always; break-after: page; }
section:last-of-type { page-break-after: auto; break-after: auto; }
aside { display: none; }
*, *::before, *::after { animation: none !important; transition: none !important; }
table { border-collapse: collapse; }
th { text-align: left; font-weight: 600; color: #172026; padding: 14px 18px; border-bottom: 2px solid #172026; }
td { padding: 14px 18px; border-bottom: 1px solid #D8D2C6; vertical-align: top; }
section.dark th { color: #F5F3EE; border-bottom-color: #F5F3EE; }
section.dark td { border-bottom-color: #3A4852; }
"""
html = ("<!DOCTYPE html><html><head><meta charset='utf-8'>"
        + "".join(f"<link rel='stylesheet' href='{h}'>" for h in fonts)
        + f"<title>{deck['title']}</title>"
        + f"<style>{(DECK / 'deck.css').read_text()}\n{frame}</style></head><body>"
        + "\n".join(slides) + "</body></html>")

with tempfile.TemporaryDirectory() as tmp:
    page = Path(tmp) / "slides.html"
    page.write_text(html)
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=10000",
                    f"--print-to-pdf={OUT}", page.as_uri()], check=True, capture_output=True)
print(OUT, f"({len(slides)} slides)")
