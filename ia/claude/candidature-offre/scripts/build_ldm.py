"""Met en page une lettre de motivation (.docx, une page, Times New Roman 12 pt, marges 2 cm).

python build_ldm.py lettre.json sortie.docx

lettre.json :
{
  "nom": "Prénom NOM",
  "contacts": "mail | téléphone | ville",
  "destinataire": "Entreprise, équipe",
  "lieu_date": "Paris, le 16 décembre 2026",
  "objet": "Objet : Candidature – <intitulé exact> – <contrat>, à partir de <date>",
  "salutation": "Madame, Monsieur,",
  "paragraphes": ["...", "...", "..."]
}
Affiche le nombre de mots du corps de la lettre.
"""
import json
import sys

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

L = json.load(open(sys.argv[1], encoding="utf-8"))
out = sys.argv[2]

d = docx.Document()
s = d.sections[0]
s.page_height, s.page_width = Cm(29.7), Cm(21)
for a in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(s, a, Cm(2.0))
st = d.styles["Normal"]
st.font.name, st.font.size = "Times New Roman", Pt(12)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")


def p(text, bold=False, size=None, align=None, after=6):
    q = d.add_paragraph()
    r = q.add_run(text)
    r.bold = bold
    if size:
        r.font.size = Pt(size)
    if align is not None:
        q.alignment = align
    q.paragraph_format.space_after = Pt(after)
    return q


p(L["nom"], True, 18, WD_ALIGN_PARAGRAPH.CENTER, 2)
p(L["contacts"], False, 10, WD_ALIGN_PARAGRAPH.CENTER, 18)
p(L["destinataire"], after=12)
p(L["lieu_date"], align=WD_ALIGN_PARAGRAPH.RIGHT, after=14)
p(L["objet"], bold=True, after=14)
p(L.get("salutation", "Madame, Monsieur,"), after=10)
for t in L["paragraphes"]:
    p(t, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=9)
p(L["nom"], align=WD_ALIGN_PARAGRAPH.RIGHT, after=0).paragraph_format.space_before = Pt(10)
d.save(out)
print(sum(len(t.split()) for t in L["paragraphes"]), "mots")
