"""Сборка отчёта по учебной практике: python build_report.py"""
from gost import Report
import part1
import part2
import part3
import part4

OUT = "ЯковлевАВ_УП_Отчет.docx"


def build(stats):
    r = Report()
    part1.title_page(r)
    part1.annotation(r, stats)
    part1.contents(r)
    part1.introduction(r)
    part1.chapter1(r)
    part2.chapter2(r)
    part3.chapter3(r)
    part4.chapter4(r)
    main = {"fig": r.fig_no, "tab": r.tab_no, "formula": r.formula_no, "src": len(part4.SOURCES)}
    part4.conclusion(r)
    part4.glossary(r)
    part4.sources(r)
    part4.appendices(r)
    return r, main


if __name__ == "__main__":
    import sys
    _, st = build({"fig": 0, "tab": 0, "formula": 0, "src": 0})
    if len(sys.argv) > 1:
        st["pages"] = int(sys.argv[1])
    st["tab"] += 1                      # таблица глоссария входит в основную часть
    r, _ = build(st)
    r.save(OUT)
    print("saved", OUT, st)
