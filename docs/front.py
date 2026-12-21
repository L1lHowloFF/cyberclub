"""Стр. 1–5 для DOCX-версии: титульный лист, индивидуальное задание и рабочий график.

Текст повторяет подписанные бланки (docs/scan/*.pdf), но без подписей. В PDF-версию
вместо этих страниц вставляются сами сканы.
"""
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

from gost import _set_font

STUDENT = "Яковлев А.В."
HEAD = "Файзуллин Р.В."
CHIEF = "Беляев П.В."

TASK_ITEMS = [
    ("1.1. Изучить: ", "научную и техническую литературу, стандарты, документацию среды "
     "разработки и применяемых программных средств, включая издания на иностранном языке."),
    ("1.2. Практически выполнить: ", "обследовать предметную область и построить модель "
     "основного бизнес-процесса; спроектировать логическую и реализовать физическую модель "
     "данных для его автоматизации; разработать алгоритмы решения поставленной задачи и "
     "реализовать их на языке Питон средствами процедурного программирования и на языке "
     "Джава средствами объектно-ориентированного программирования, применив типовые "
     "структуры данных; провести тестирование и отладку; сформировать организационное "
     "обеспечение и оформить отчёт. Разработка ведётся в системе контроля версий; обсуждение "
     "результатов и рецензирование кода выполняются в составе команды."),
    ("1.3. Ознакомиться: ", "с действующими нормативно-правовыми документами и стандартами "
     "по теме практики, стандартами оформления программного кода и условиями лицензирования "
     "используемых программных средств."),
    ("1.4. Выполнить на иностранном языке: ", "перевод фрагмента профессионального источника "
     "по теме практики, аннотацию к отчёту с глоссарием основных терминов и устное "
     "представление результатов работы."),
    ("1.5. Оценить: ", "требования рынка труда к специалистам в рассматриваемой области и "
     "предложения образовательных программ, определив приоритеты собственного "
     "профессионального роста."),
]

_SHOW = ("Представление руководителю практики материала согласно содержанию выше указанного "
         "этапа, реализуемого на {} неделях практики; а также иного ранее непредставленного "
         "материала предыдущих этапов практики в случае наличия отметок о невыполнении")

SCHEDULE = [
    ("1", "01.09.2026", "Подготовительный этап, включающий организационное собрание (Вводная "
     "лекция о порядке организации и прохождения производственной практики, инструктаж по "
     "технике безопасности, получение задания на практику, ознакомление с материалами по "
     "практике в СДО)"),
    ("1-4", "01.09.2026-\n28.09.2026", "Исследовательский этап. (Освоение среды разработки и "
     "системы контроля версий; описание основного бизнес-процесса; перевод фрагмента "
     "иностранного источника; формирование списка источников.)"),
    ("5", "29.09.2026", "Представление руководителю практики структурированного материала "
     "согласно содержанию выше указанного этапа"),
    ("5-9", "29.09.2026-\n02.11.2026", "Аналитический этап. (Модель основного бизнес-процесса "
     "в принятой нотации; выявление автоматизируемых операций; логическая модель данных "
     "предметной области; разработка алгоритмов решения поставленной задачи, построение их "
     "схем и оценка вычислительной сложности; процедурная реализация алгоритмов на языке "
     "Питон.)"),
    ("10", "03.11.2026", _SHOW.format("5-8")),
    ("10-12", "03.11.2026-\n23.11.2026", "Организационный и объектно-ориентированный этап. "
     "(Проектирование классов, иерархий наследования и интерфейсов и реализация решения на "
     "языке Джава средствами объектно-ориентированного программирования; сопоставление "
     "процедурной и объектно-ориентированной реализаций; состав, роли и требуемые "
     "компетенции участников команды, обмен решениями и взаимное рецензирование кода; "
     "оценка требований рынка труда и предложений образовательных программ, определение "
     "приоритетов профессионального роста.)"),
    ("13", "24.11.2026", _SHOW.format("9-12")),
    ("13-15", "24.11.2026-\n14.12.2026", "Проектный этап и тестирование. (Физическая модель "
     "данных средствами системы управления базами данных; составление тестовых сценариев, "
     "выявление и устранение ошибок, оценка качества программного кода; организация "
     "хранения кода, данных и документации; описание предлагаемого проектного решения.)"),
    ("16", "15.12.2026", _SHOW.format("13-15")),
    ("16", "15.12.2026-\n20.12.2026", "Подготовка окончательной версии отчета по практике "
     "(Оформление материалов отчета в требуемом формате в соответствии с требованиями на "
     "оформление письменных учебных работ студентов; подготовка аннотации и глоссария на "
     "иностранном языке; устное представление результатов работы на иностранном языке.)"),
    ("16", "21.12.2026", "Представление руководителю практики окончательной версии отчета по "
     "практике, загруженной в СДО"),
]


# ---------------------------------------------------------------- примитивы
def _p(r, text="", size=12, bold=False, italic=False, align="left", after=0, before=0,
       underline=False, indent=0.0):
    p = r.doc.add_paragraph()
    pf = p.paragraph_format
    pf.first_line_indent = Cm(indent)
    pf.line_spacing = 1.0
    pf.space_after, pf.space_before = Pt(after), Pt(before)
    pf.alignment = {"left": WD_ALIGN_PARAGRAPH.LEFT, "center": WD_ALIGN_PARAGRAPH.CENTER,
                    "right": WD_ALIGN_PARAGRAPH.RIGHT,
                    "justify": WD_ALIGN_PARAGRAPH.JUSTIFY}[align]
    if text:
        run = p.add_run(text)
        _set_font(run, size=size, bold=bold, italic=italic)
        run.font.underline = underline
    return p


def _run(p, text, size=12, bold=False, italic=False, underline=False):
    run = p.add_run(text)
    _set_font(run, size=size, bold=bold, italic=italic)
    run.font.underline = underline
    return run


def _page_break(r):
    p = r.doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.0
    p.add_run().add_break(WD_BREAK.PAGE)


def _no_borders(table):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), "nil")
        borders.append(el)
    tblPr.append(borders)


def _grid(r, rows, widths, borders=False):
    t = r.doc.add_table(rows=len(rows), cols=len(widths))
    if borders:
        t.style = "Table Grid"
    else:
        _no_borders(t)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    # фиксированные ширины колонок: WPS берёт их из w:tblGrid, а не из ширины ячеек
    tblPr = t._tbl.tblPr
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); tblPr.append(lay)
    tw = OxmlElement("w:tblW"); tw.set(qn("w:type"), "dxa"); tw.set(qn("w:w"), str(int(sum(widths) * 567)))
    old = tblPr.find(qn("w:tblW"))
    if old is not None:
        tblPr.remove(old)
    tblPr.append(tw)
    for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(int(w * 567)))
    for i, row in enumerate(rows):
        for j, w in enumerate(widths):
            cell = t.rows[i].cells[j]
            cell.width = Cm(w)
            spec = row[j] if j < len(row) else ""
            if isinstance(spec, str):
                spec = (spec, {})
            text, fmt = spec
            lines = text.split("\n")
            for k, line in enumerate(lines):
                p = cell.paragraphs[0] if k == 0 else cell.add_paragraph()
                pf = p.paragraph_format
                pf.first_line_indent = Cm(0)
                pf.line_spacing = 1.0
                pf.space_after = Pt(0)
                pf.alignment = {"l": WD_ALIGN_PARAGRAPH.LEFT, "c": WD_ALIGN_PARAGRAPH.CENTER,
                                "r": WD_ALIGN_PARAGRAPH.RIGHT}[fmt.get("a", "l")]
                if line:
                    _run(p, line, size=fmt.get("s", 12), bold=fmt.get("b", False),
                         italic=fmt.get("i", False))
    return t


def _university_header(r, institute=True):
    p = _p(r, align="center")
    p.add_run().add_picture(str(r_img()), width=Cm(2.6))
    _p(r, "МИНОБРНАУКИ РОССИИ", align="center")
    _p(r, "Федеральное государственное бюджетное образовательное учреждение", align="center")
    _p(r, "высшего образования", align="center", after=4)
    _p(r, "«МИРЭА - Российский технологический университет»", bold=True, align="center",
       after=4)
    _p(r, "РТУ МИРЭА", size=16, bold=True, align="center", after=4)
    if institute:
        _p(r, "Институт информационных технологий (ИИТ)", bold=True, align="center")
        _p(r, "Кафедра игровой индустрии", bold=True, align="center")


def r_img():
    from pathlib import Path
    return Path(__file__).resolve().parent / "img" / "emblem.png"


# ---------------------------------------------------------------- страницы
def title_page(r):
    _university_header(r)
    _p(r, "ОТЧЁТ ПО ПРОИЗВОДСТВЕННОЙ ПРАКТИКЕ", size=16, bold=True, align="center", before=36)
    _p(r, "Учебная практика", size=14, bold=True, align="center", after=48)
    _p(r, "приказ Университета о направлении на практику от «31» августа 2026 г. № 7109-С",
       size=13, align="center", after=60)
    small = {"a": "c", "s": 10}
    _grid(r, [
        ["Отчет представлен к\nрассмотрению:\nСтудент группы ИКБО-21-24",
         "\n\n«21» декабря 2026 г.", ("\n\n" + "_" * 10 + "   " + STUDENT, {"a": "r"})],
        ["", "", ("(подпись и расшифровка подписи)", small)],
        ["\nОтчет утвержден.\nДопущен к защите:", "", ""],
        ["\nРуководитель практики\nот кафедры", "\n\n«21» декабря 2026 г.",
         ("\n\n" + "_" * 10 + "   " + HEAD, {"a": "r"})],
        ["", "", ("(подпись и расшифровка подписи)", small)],
    ], [5.6, 4.6, 6.3])
    _p(r, "Москва 2026 г.", size=14, align="center", before=70)
    _page_break(r)


def task_pages(r):
    _university_header(r)
    _p(r, "ИНДИВИДУАЛЬНОЕ ЗАДАНИЕ НА ПРОИЗВОДСТВЕННУЮ ПРАКТИКУ", size=13, bold=True,
       align="center", before=4)
    _p(r, "Учебная практика", size=13, bold=True, align="center")
    _p(r, "Студенту 3 курса учебной группы ИКБО-21-24", size=13, bold=True, align="center")
    _p(r, "Яковлеву Антону Владиславовичу", size=13, bold=True, align="center")
    p = _p(r, align="justify")
    _run(p, "Место и время практики: ", bold=True)
    _run(p, "РТУ МИРЭА кафедра игровой индустрии, с 01 сентября 2026 г. по 21 декабря 2026 г.",
         underline=True)
    p = _p(r, align="left", before=6)
    _run(p, "Должность на практике: ", bold=True)
    _run(p, "  студент" + " " * 60, underline=True)
    _p(r, "1. СОДЕРЖАНИЕ ПРАКТИКИ:", bold=True)
    for head, text in TASK_ITEMS:
        p = _p(r, align="justify")
        _run(p, head)
        _run(p, text)
    p = _p(r, align="justify")
    _run(p, "2.   ДОПОЛНИТЕЛЬНОЕ ЗАДАНИЕ: ", bold=True)
    _run(p, "нет")
    p = _p(r, align="justify")
    _run(p, "3.   ОРГАНИЗАЦИОННО-МЕТОДИЧЕСКИЕ УКАЗАНИЯ: ", bold=True)
    _run(p, "в процессе практики рекомендуется использовать периодические издания и "
         "отраслевую литературу годом издания не старше 5 лет от даты начала прохождения "
         "практики.")
    _page_break(r)

    sig = {"a": "c", "s": 9, "i": True}
    line = "_" * 18
    _grid(r, [
        ["Руководитель практики от кафедры\n«01» сентября 2026 г.", ("\n" + line, {"a": "c"}),
         f"\n({HEAD})"],
        ["", ("Подпись", sig), ""],
        ["\nЗадание получил\n«01» сентября 2026 г.", ("\n\n" + line, {"a": "c"}),
         f"\n\n({STUDENT})"],
        ["", ("Подпись", sig), ""],
        [("\n\nСОГЛАСОВАНО:", {"b": True}), "", ""],
        ["Заведующий кафедрой:\n\n«01» сентября 2026 г.", ("\n\n" + line, {"a": "c"}),
         f"\n\n({CHIEF})"],
        ["", ("Подпись", sig), ""],
    ], [8.0, 4.5, 4.0])
    _p(r, "Проведенные инструктажи:", bold=True, before=24, after=6)
    who = f"{CHIEF}, зав. каф. игровой\nиндустрии"
    rows = []
    for kind in ("Охрана труда:", "Техника безопасности:", "Пожарная безопасность:"):
        rows += [
            [kind, "", "«01» сентября 2026 г."],
            ["Инструктирующий", ("_" * 22, {"a": "c"}), who],
            ["", ("Подпись", sig), ""],
            ["Инструктируемый", ("_" * 22, {"a": "c"}), STUDENT],
            ["", ("Подпись", sig), ""],
        ]
    rows += [
        ["С правилами внутреннего распорядка ознакомлен:", "", "«01» сентября 2026 г."],
        ["", ("_" * 22, {"a": "c"}), STUDENT],
        ["", ("Подпись", sig), ""],
    ]
    t = _grid(r, rows, [5.0, 5.5, 6.0])
    t.alignment = WD_TABLE_ALIGNMENT.RIGHT
    _page_break(r)


def schedule_pages(r):
    _university_header(r, institute=False)
    _p(r, "РАБОЧИЙ ГРАФИК", size=13, bold=True, align="center", before=4)
    _p(r, "ПРОВЕДЕНИЯ ПРОИЗВОДСТВЕННОЙ ПРАКТИКИ", size=13, bold=True, align="center")
    _p(r, "студента Яковлева А.В. 3 курса группы ИКБО-21-24 очной формы обучения, "
       "обучающегося по направлению подготовки 09.03.04 Программная инженерия, профиль "
       "«Разработка и дизайн компьютерных игр и мультимедийных приложений».", align="justify",
       after=4)
    head = {"a": "c", "b": True, "s": 11}
    rows = [[("Неделя", head), ("Сроки\nвыполнения", head), ("Этап", head),
             ("Отметка о\nвыполнении", head)]]
    rows += [[(w, {"s": 11}), (d, {"s": 11}), (s, {"s": 11}), ""] for w, d, s in SCHEDULE]
    t = _grid(r, rows, [1.9, 2.6, 9.1, 2.9], borders=True)
    trpr = t.rows[0]._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader"); el.set(qn("w:val"), "true"); trpr.append(el)
    _p(r, "", after=12)
    _grid(r, [
        ["Руководитель практики от\nкафедры", "\n" + "_" * 18 + f"/{HEAD}, доцент, к.э.н./"],
        ["Обучающийся", "_" * 18 + f"/{STUDENT}/"],
        [("Согласовано:", {"b": True}), ""],
        ["Заведующий кафедрой", "_" * 18 + f"/{CHIEF}, к.т.н./"],
    ], [5.5, 11.0])


def front_matter(r):
    title_page(r)
    task_pages(r)
    schedule_pages(r)
