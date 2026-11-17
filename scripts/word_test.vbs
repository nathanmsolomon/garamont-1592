' Word check for the Garamont TrueType fonts: per size, a roman line and an italic line
' set by Ctrl+I (Font.Italic), ligatures on, exported to PDF. Keep the text ASCII:
' cscript reads this file as ANSI.
' Usage: cscript //nologo word_test.vbs <out.pdf>
Dim w, d, r, fams, i, n
fams = Array("Garamont 1592 Cicero", "Garamont 1592 S. Augustin", "Garamont 1592 Parangon", "Garamont 1592 Garamond")
Set w = CreateObject("Word.Application")
w.Visible = False
Set d = w.Documents.Add
For i = 0 To 3
  n = d.Paragraphs.Count
  Set r = d.Paragraphs(n).Range
  r.Text = "Quousque tandem abutere patientia nostra, quam diu etiam furor iste tuus nos eludet."
  r.Font.Name = fams(i): r.Font.Size = 14: r.Font.Italic = False: r.Font.Ligatures = 15
  r.InsertParagraphAfter
  Set r = d.Paragraphs(n + 1).Range
  r.Text = "Quem ad finem sese effrenata iactabit audacia? Nihilne te nocturnum praesidium."
  r.Font.Name = fams(i): r.Font.Size = 14: r.Font.Italic = True: r.Font.Ligatures = 15
  r.InsertParagraphAfter
Next
d.ExportAsFixedFormat WScript.Arguments(0), 17
d.Close False
w.Quit
WScript.Echo "exported"
