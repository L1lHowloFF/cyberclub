"""Оформление отчёта по ГОСТ 7.32-2017 средствами python-docx."""
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

FONT = "Times New Roman"
MONO = "Courier New"


def _set_font(run_or_style, name=FONT, size=14, bold=None, italic=None):
    f = run_or_style.font
    f.name = name
    f.size = Pt(size)
    if bold is not None:
        f.bold = bold
    if italic is not None:
        f.italic = italic
    rpr = run_or_style.element.get_or_add_rPr() if hasattr(run_or_style.element, "get_or_add_rPr") \
        else run_or_style.element.rPr
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(a), name)


# стр. 1–5 отчёта — подписанные титульный лист, задание и рабочий график (сканы)
FIRST_PAGE = 6


class Report:
    def __init__(self, front=False):
        self.doc = Document()
        self.fig_no = 0
        self.tab_no = 0
        self.formula_no = 0
        self.appendix = None          # буква текущего приложения
        s = self.doc.sections[0]
        s.page_height, s.page_width = Cm(29.7), Cm(21.0)
        s.left_margin, s.right_margin = Cm(3.0), Cm(1.5)
        s.top_margin, s.bottom_margin = Cm(2.0), Cm(2.0)
        s.footer_distance = Cm(1.0)
        s.different_first_page_header_footer = False
        self._styles()
        self.front = front
        self._no_break = False
        if not front:
            # PDF-версия: тело отчёта без стр. 1–5 (их заменяют сканы), нумерация с 6
            self._page_numbers(s)
            pg = OxmlElement("w:pgNumType")
            pg.set(qn("w:start"), str(FIRST_PAGE))
            s._sectPr.append(pg)

    def begin_body(self):
        """DOCX-версия: после титула, задания и графика — новый раздел с номерами страниц."""
        if not self.front:
            return
        sec = self.doc.add_section(WD_SECTION.NEW_PAGE)
        sec.footer.is_linked_to_previous = False
        self._page_numbers(sec)
        self._no_break = True

    # ------------------------------------------------------------------ стили
    def _styles(self):
        st = self.doc.styles
        n = st["Normal"]
        _set_font(n, size=14)
        pf = n.paragraph_format
        pf.first_line_indent = Cm(1.25)
        pf.line_spacing = 1.5
        pf.space_before = pf.space_after = Pt(0)
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf.widow_control = True
        for name, size in (("Heading 1", 14), ("Heading 2", 14), ("Heading 3", 14)):
            h = st[name]
            _set_font(h, size=size, bold=True)
            h.font.color.rgb = None
            rpr = h.element.rPr
            for tag in ("w:color",):
                el = rpr.find(qn(tag))
                if el is not None:
                    rpr.remove(el)
            hp = h.paragraph_format
            hp.first_line_indent = Cm(1.25)
            hp.left_indent = Cm(0)
            hp.line_spacing = 1.5
            hp.space_before = Pt(0)
            hp.space_after = Pt(12) if name == "Heading 1" else Pt(6)
            hp.keep_with_next = True
            hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        # убрать темовые шрифты (Calibri/Cambria) и задать русский язык документа
        root = st.element
        for rf in root.iter(qn("w:rFonts")):
            for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
                if rf.get(qn(a)) is not None:
                    del rf.attrib[qn(a)]
            for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
                rf.set(qn(a), FONT)
        for lang in root.iter(qn("w:lang")):
            lang.set(qn("w:val"), "ru-RU")
            lang.set(qn("w:eastAsia"), "ru-RU")
        for i in (1, 2):
            t = st[f"toc {i}"] if f"toc {i}" in [x.name for x in st] else st.add_style(f"toc {i}", 1)
            _set_font(t, size=14)
            t.paragraph_format.first_line_indent = Cm(0)
            t.paragraph_format.left_indent = Cm(0 if i == 1 else 0.6)
            t.paragraph_format.line_spacing = 1.5
            t.paragraph_format.space_after = Pt(0)

    def _page_numbers(self, section):
        p = section.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        self._field(p, "PAGE", "2")

    @staticmethod
    def _field(paragraph, instr, placeholder=""):
        run = paragraph.add_run()
        _set_font(run, size=14)
        b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin")
        i = OxmlElement("w:instrText"); i.set(qn("xml:space"), "preserve"); i.text = f" {instr} "
        sep = OxmlElement("w:fldChar"); sep.set(qn("w:fldCharType"), "separate")
        t = OxmlElement("w:t"); t.text = placeholder
        e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end")
        for el in (b, i, sep, t, e):
            run._r.append(el)

    # ------------------------------------------------------------- примитивы
    def par(self, text="", align=None, indent=True, bold=False, italic=False, size=14,
            space_after=0, keep_next=False, line=1.5):
        p = self.doc.add_paragraph()
        if align == "center":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif align == "left":
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        elif align == "right":
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        if not indent or align in ("center", "right"):
            p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = line
        if keep_next:
            p.paragraph_format.keep_with_next = True
        self._runs(p, text, bold, italic, size)
        return p

    @staticmethod
    def _runs(p, text, bold=False, italic=False, size=14, font=FONT):
        """Текст с разметкой **жирный** и _{нижний индекс}, ^{верхний индекс}."""
        import re
        parts = re.split(r"(\*\*.+?\*\*|_\{.+?\}|\^\{.+?\})", text)
        for part in parts:
            if not part:
                continue
            r_bold, sub, sup = bold, False, False
            if part.startswith("**"):
                part, r_bold = part[2:-2], True
            elif part.startswith("_{"):
                part, sub = part[2:-1], True
            elif part.startswith("^{"):
                part, sup = part[2:-1], True
            r = p.add_run(part)
            _set_font(r, font, size, r_bold, italic)
            if sub:
                r.font.subscript = True
            if sup:
                r.font.superscript = True

    def page_break(self):
        p = self.doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        p.add_run().add_break(WD_BREAK.PAGE)

    def structural(self, title, toc=True, new_page=True):
        """Структурный элемент: ВВЕДЕНИЕ, ЗАКЛЮЧЕНИЕ и т.п. — по центру, обычно с новой страницы."""
        if self._no_break:
            new_page, self._no_break = False, False
        if not toc:
            p = self.par(title.upper(), align="center", bold=True, space_after=12)
            p.paragraph_format.page_break_before = new_page
            p.paragraph_format.keep_with_next = True
            return p
        h = self.doc.add_heading(level=1)
        h.paragraph_format.page_break_before = new_page
        if not new_page:
            h.paragraph_format.space_before = Pt(18)
        h.alignment = WD_ALIGN_PARAGRAPH.CENTER
        h.paragraph_format.first_line_indent = Cm(0)
        r = h.add_run(title.upper())
        _set_font(r, size=14, bold=True)
        return h

    def h1(self, title):
        h = self.doc.add_heading(level=1)
        h.paragraph_format.page_break_before = True
        r = h.add_run(title.upper())
        _set_font(r, size=14, bold=True)

    def h2(self, title):
        h = self.doc.add_heading(level=2)
        h.paragraph_format.space_before = Pt(12)
        r = h.add_run(title)
        _set_font(r, size=14, bold=True)

    def h3(self, title):
        h = self.doc.add_heading(level=3)
        h.paragraph_format.space_before = Pt(6)
        r = h.add_run(title)
        _set_font(r, size=14, bold=True)

    def bullets(self, items, numbered=False):
        for i, it in enumerate(items, 1):
            marker = f"{i})" if numbered else "–"
            p = self.par(f"{marker} {it}")
            p.paragraph_format.first_line_indent = Cm(1.25)

    # ---------------------------------------------------------- рисунки
    def figure(self, path, caption, width_cm=16.0):
        self.fig_no += 1
        num = f"{self.appendix}.{self.fig_no}" if self.appendix else str(self.fig_no)
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.line_spacing = 1.0
        p.add_run().add_picture(path, width=Cm(width_cm))
        c = self.par(f"Рисунок {num} – {caption}", align="center", space_after=6)
        return num

    def next_fig(self):
        return f"{self.appendix}.{self.fig_no + 1}" if self.appendix else str(self.fig_no + 1)

    def next_tab(self):
        return f"{self.appendix}.{self.tab_no + 1}" if self.appendix else str(self.tab_no + 1)

    # ---------------------------------------------------------- таблицы
    def table(self, caption, header, rows, widths=None, size=12, align=None):
        self.tab_no += 1
        num = f"{self.appendix}.{self.tab_no}" if self.appendix else str(self.tab_no)
        cap = self.par(f"Таблица {num} – {caption}", align="left", indent=False, keep_next=True)
        cap.paragraph_format.space_before = Pt(6)
        t = self.doc.add_table(rows=1, cols=len(header))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        self._row(t.rows[0], header, size, bold=True, center=True)
        for cell in t.rows[0].cells:
            shd = OxmlElement("w:shd")
            shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), "E7E6E6")
            cell._tc.get_or_add_tcPr().append(shd)
        self._repeat_header(t.rows[0])
        for r in rows:
            self._row(t.add_row(), r, size, align=align)
        if widths:
            for row in t.rows:
                for i, w in enumerate(widths):
                    row.cells[i].width = Cm(w)
        # таблица на всю ширину текста (16,5 см)
        tblPr = t._tbl.tblPr
        tblW = tblPr.find(qn("w:tblW"))
        if tblW is None:
            tblW = OxmlElement("w:tblW")
            tblPr.append(tblW)
        tblW.set(qn("w:type"), "pct")
        tblW.set(qn("w:w"), "5000")
        # шапка не отрывается от первой строки данных (нет «висячих» шапок)
        for row in t.rows[:2]:
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.paragraph_format.keep_with_next = True
        after = self.doc.add_paragraph()
        after.paragraph_format.first_line_indent = Cm(0)
        after.paragraph_format.line_spacing = 1.0
        after.paragraph_format.space_after = Pt(0)
        return num

    def _row(self, row, values, size, bold=False, center=False, align=None):
        for i, v in enumerate(values):
            cell = row.cells[i]
            cell.paragraphs[0].text = ""
            lines = str(v).split("\n")
            for k, line in enumerate(lines):
                p = cell.paragraphs[0] if k == 0 else cell.add_paragraph()
                p.paragraph_format.first_line_indent = Cm(0)
                p.paragraph_format.line_spacing = 1.0
                p.paragraph_format.space_after = Pt(0)
                a = align[i] if align else None
                if center or a == "c":
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                else:
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                self._runs(p, line, bold, False, size)

    @staticmethod
    def _repeat_header(row):
        trpr = row._tr.get_or_add_trPr()
        el = OxmlElement("w:tblHeader")
        el.set(qn("w:val"), "true")
        trpr.append(el)

    # ---------------------------------------------------------- формулы, листинги
    def formula(self, text):
        self.formula_no += 1
        p = self.doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(6)
        ts = p.paragraph_format.tab_stops
        ts.add_tab_stop(Cm(8.25), alignment=1)     # центр
        ts.add_tab_stop(Cm(16.5), alignment=2)     # правый край
        self._runs(p, "\t" + text + "\t(" + str(self.formula_no) + ")", italic=False)
        return self.formula_no

    def code(self, text, size=10):
        for line in text.rstrip("\n").split("\n"):
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            pf = p.paragraph_format
            pf.first_line_indent = Cm(0)
            pf.line_spacing = 1.0
            pf.space_after = Pt(0)
            r = p.add_run(line if line else " ")
            _set_font(r, MONO, size)

    def listing_caption(self, caption):
        self.par(caption, align="left", indent=False, keep_next=True, space_after=3)

    # ---------------------------------------------------------- содержание
    def toc(self):
        p = self.doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        self._field(p, 'TOC \\o "1-2" \\h \\z \\u',
                    "Обновите поле: правая кнопка мыши → «Обновить поле» → «Обновить целиком»")

    def update_fields_on_open(self):
        settings = self.doc.settings.element
        el = OxmlElement("w:updateFields")
        el.set(qn("w:val"), "true")
        settings.append(el)

    def save(self, path):
        self.update_fields_on_open()
        self.doc.save(path)


__all__ = ["Report", "Cm", "Pt", "WD_ALIGN_PARAGRAPH", "WD_SECTION", "WD_LINE_SPACING", "_set_font"]
