"""Открыть DOCX в WPS, обновить содержание и поля, сохранить PDF (и при необходимости DOCX)."""
import sys, os
import win32com.client as w

src, pdf = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
save_docx = len(sys.argv) > 3 and sys.argv[3] == "save"
app = w.DispatchEx("KWps.Application")
app.Visible = False
app.DisplayAlerts = 0
try:
    doc = app.Documents.Open(src, False, False)
    n = doc.TablesOfContents.Count
    for i in range(1, n + 1):
        doc.TablesOfContents(i).Update()
    doc.Fields.Update()
    doc.Repaginate()
    for i in range(1, n + 1):          # второй проход: номера страниц после вставки строк содержания
        doc.TablesOfContents(i).Update()
    print("toc", n, "pages", doc.ComputeStatistics(2))
    doc.ExportAsFixedFormat(pdf, 17)
    if save_docx:
        doc.Save()
    doc.Close(0)
finally:
    app.Quit()
print("pdf", os.path.exists(pdf))
