"""Финальная сборка: DOCX -> WPS (содержание, PDF) -> подсчёт страниц -> склейка со сканами.

Стр. 1–5 итогового PDF — подписанные титульный лист, индивидуальное задание и рабочий
график (docs/scan/*.pdf), далее отчёт с нумерацией от 6.
"""
import subprocess
import sys
from pathlib import Path

import pymupdf

HERE = Path(__file__).resolve().parent
DOCX = HERE / "ЯковлевАВ_УП_Отчет.docx"
BODY = HERE / "_body.pdf"
OUT = HERE / "ЯковлевАВ_УП_Отчет.pdf"
SCAN = next((HERE / "scan").glob("*.pdf"))
FIRST = 6


def run(*args):
    subprocess.run([sys.executable, *map(str, args)], cwd=HERE, check=True)


def appendix_a_page(pdf):
    d = pymupdf.open(pdf)
    for i, p in enumerate(d):
        if "ПРИЛОЖЕНИЕ А" in [x.strip() for x in p.get_text().split("\n")[:3]]:
            return i + FIRST
    raise SystemExit("Приложение А не найдено")


run("build_report.py")
run("wps_render.py", DOCX, BODY)
pages = appendix_a_page(BODY) - 1
run("build_report.py", pages)
run("wps_render.py", DOCX, BODY, "save")
assert appendix_a_page(BODY) - 1 == pages, "число страниц сдвинулось — запустите ещё раз"

out = pymupdf.open()
scan = pymupdf.open(SCAN)
for i in range(scan.page_count):               # сканы — на лист A4
    page = out.new_page(width=595.28, height=841.89)
    page.show_pdf_page(page.rect, scan, i, keep_proportion=False)
out.insert_pdf(pymupdf.open(BODY))
out.set_metadata({"title": "Отчёт по учебной практике «Работа киберспортивного клуба»",
                  "author": "Яковлев А. В."})
out.save(OUT, garbage=3, deflate=True)
BODY.unlink()
print(f"основная часть: {pages} с., всего: {out.page_count} с. -> {OUT.name}")
