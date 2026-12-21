"""Сборка отчёта по учебной практике: python build_report.py"""
from gost import Report
import part1
import part2
import part3
import part4

OUT = "ЯковлевАВ_УП_Отчет.docx"


def build(stats, front=False):
    r = Report(front=front)
    if front:
        import front as fm
        fm.front_matter(r)
        r.begin_body()
    part1.annotation(r, stats)
    part1.glossary_front(r)
    part1.abbreviations(r)
    part1.contents(r)
    part1.introduction(r)
    part1.chapter1(r)
    part2.chapter2(r)
    part3.chapter3(r)
    part4.chapter4(r)
    main = {"fig": r.fig_no, "tab": r.tab_no, "formula": r.formula_no, "src": len(part4.SOURCES)}
    part4.conclusion(r)
    part4.sources(r)
    part4.appendices(r)
    return r, main


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("pages", nargs="?", type=int, help="число страниц без приложений")
    ap.add_argument("--front", action="store_true", help="с титулом, заданием и графиком")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    _, st = build({"fig": 0, "tab": 0, "formula": 0, "src": 0}, a.front)
    if a.pages:
        st["pages"] = a.pages
    r, _ = build(st, a.front)
    r.save(a.out)
    print("saved", a.out, st)
