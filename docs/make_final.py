"""Финальная сборка двух файлов для СДО.

* ЯковлевАВ_УП_Отчет.pdf  — стр. 1–5: подписанные сканы (docs/scan/*.pdf), далее отчёт;
* ЯковлевАВ_УП_Отчет.docx — тот же отчёт, стр. 1–5 набраны текстом без подписей (front.py).

Содержание обновляется в WPS Office (wps_render.py), число страниц без приложений
вписывается в аннотацию автоматически.
"""
import subprocess
import sys
from pathlib import Path

import pymupdf

HERE = Path(__file__).resolve().parent
NAME = "ЯковлевАВ_УП_Отчет"
BODY_DOCX, BODY_PDF = HERE / "_body.docx", HERE / "_body.pdf"
FULL_DOCX, FULL_PDF = HERE / f"{NAME}.docx", HERE / "_full.pdf"
OUT_PDF = HERE / f"{NAME}.pdf"
SCAN = next((HERE / "scan").glob("*.pdf"))
FIRST = 6


def run(*args):
    subprocess.run([sys.executable, *map(str, args)], cwd=HERE, check=True)


def find_page(pdf, title, offset):
    d = pymupdf.open(pdf)
    for i, p in enumerate(d):
        if title in [x.strip() for x in p.get_text().split("\n")[:3]]:
            return i + offset
    raise SystemExit(f"{title} не найдено в {pdf}")


# 1. тело отчёта (нумерация с 6) -> число страниц до приложений
run("build_report.py", "--out", BODY_DOCX)
run("wps_render.py", BODY_DOCX, BODY_PDF)
pages = find_page(BODY_PDF, "ПРИЛОЖЕНИЕ А", FIRST) - 1
run("build_report.py", pages, "--out", BODY_DOCX)
run("wps_render.py", BODY_DOCX, BODY_PDF)
assert find_page(BODY_PDF, "ПРИЛОЖЕНИЕ А", FIRST) - 1 == pages, "число страниц сдвинулось"

# 2. DOCX с набранными стр. 1–5
run("build_report.py", pages, "--front", "--out", FULL_DOCX)
run("wps_render.py", FULL_DOCX, FULL_PDF, "save")
assert find_page(FULL_PDF, "АННОТАЦИЯ", 1) == FIRST, "титул, задание и график не равны 5 с."
assert find_page(FULL_PDF, "ПРИЛОЖЕНИЕ А", 1) - 1 == pages

# 3. PDF: сканы + тело
out = pymupdf.open()
scan = pymupdf.open(SCAN)
for i in range(scan.page_count):
    page = out.new_page(width=595.28, height=841.89)
    page.show_pdf_page(page.rect, scan, i, keep_proportion=False)
out.insert_pdf(pymupdf.open(BODY_PDF))
out.set_metadata({"title": "Отчёт по учебной практике «Работа киберспортивного клуба»",
                  "author": "Яковлев А. В."})
out.save(OUT_PDF, garbage=3, deflate=True)
n_docx = pymupdf.open(FULL_PDF).page_count
for f in (BODY_DOCX, BODY_PDF, FULL_PDF):
    f.unlink()
print(f"без приложений: {pages} с.; PDF: {out.page_count} с.; DOCX: {n_docx} с.")
