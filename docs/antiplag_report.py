"""Отчёт о проверке уникальности (contentuniq.com) из снимков экрана -> DOCX -> PDF (WPS)."""
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

from gost import _set_font

OUT = "ЯковлевАВ_УП_Антиплагиат.docx"
d = Document()
s = d.sections[0]
s.page_height, s.page_width = Cm(29.7), Cm(21.0)
s.left_margin, s.right_margin, s.top_margin, s.bottom_margin = Cm(3), Cm(1.5), Cm(2), Cm(2)
_set_font(d.styles["Normal"], size=14)


def par(text="", bold=False, center=False, size=14, after=6, indent=True):
    p = d.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.first_line_indent = Cm(1.25 if indent and not center else 0)
    pf.line_spacing, pf.space_after = 1.15, Pt(after)
    r = p.add_run(text)
    _set_font(r, size=size, bold=bold)
    return p


par("ОТЧЁТ О ПРОВЕРКЕ ТЕКСТА НА УНИКАЛЬНОСТЬ", bold=True, center=True, after=12)
par("Отчёт по учебной практике «Работа киберспортивного клуба»", center=True, after=0)
par("Студент: Яковлев А. В., группа ИКБО-21-24", center=True, after=0)
par("Руководитель практики: Файзуллин Р. В.", center=True, after=18)
for t in ("Сервис проверки: Контент Уник (https://contentuniq.com/)",
          "Дата проверки: 21.12.2026",
          "Проверяемый файл: ЯковлевАВ_УП_Отчет.docx"):
    par(t, indent=False, after=0)
par("", after=0)
par("Проверен основной текст отчёта: аннотация, глоссарий, список сокращений, нормативные "
    "документы, введение, главы 1–4 с выводами, заключение на русском и английском языках "
    "(66 тыс. символов). Бесплатная версия сервиса принимает не более 50 тыс. символов за одну "
    "проверку, поэтому текст проверен двумя частями. Список использованных источников и "
    "листинги программного кода в приложениях не проверялись. Результаты приведены в таблице 1.")
p = par("Таблица 1 – Результаты проверки", indent=False, after=3)
rows = [("Часть", "Состав", "Символов", "Уникальность"),
        ("1", "аннотация, глоссарий, введение, главы 1–3", "49 141", "93 %"),
        ("2", "окончание главы 3, глава 4, заключение", "17 085", "88 %"),
        ("Итого", "среднее, взвешенное по объёму", "66 226", "≈ 92 %")]
t = d.add_table(rows=4, cols=4)
t.style = "Table Grid"
t.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, row in enumerate(rows):
    for j, v in enumerate(row):
        c = t.rows[i].cells[j]
        c.width = Cm([2.0, 8.5, 3.0, 3.0][j])
        c.paragraphs[0].text = ""
        r = c.paragraphs[0].add_run(v)
        _set_font(r, size=12, bold=i in (0, 3))
        if j != 1:
            c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
par("", after=0)
par("Найденные совпадения не превышают 3 % с одним источником и относятся к "
    "общеупотребительным формулировкам и терминам; совпадение с github.com относится к "
    "собственному репозиторию автора (https://github.com/L1lHowloFF/cyberclub). Снимки экрана "
    "страницы результатов приведены на рисунках 1 и 2.")
for k, (img, cap) in enumerate((("antiplag/part1_93.jpg", "Результат проверки части 1: уникальность 93 %"),
                                ("antiplag/part2_88.jpg", "Результат проверки части 2: уникальность 88 %")), 1):
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(img, width=Cm(16.5))
    par(f"Рисунок {k} – {cap}", center=True, after=6)
d.save(OUT)
print("saved", OUT)
