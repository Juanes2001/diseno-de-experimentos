"""Mini-biblioteca para escribir un .docx (OOXML) con zipfile: estilos, párrafos con marcado en línea, tablas,
imágenes, ecuaciones OMML, campos (SEQ, PAGE, TOC), marcadores, notas al pie y numeración de listas.

Marcado en línea: **negrita**, //cursiva//, _{subíndice}, ^{superíndice}, {{fn}} (referencia a la nota al pie),
==resaltado amarillo==, `código`, salto de línea con \n.

Copia adaptada de talleres/taller-01-fabrica-concentrado/codigo/analisis/docx_lib/ooxml.py (que a su vez adapta
scripts/tema-06/informe-caso/ooxml.py). Cambios aquí: \x03 (separa «_» y «{» literales), tablas sin fila de
encabezado (header=None) y tamaño de código."""
import re
import struct
import zipfile
from xml.sax.saxutils import escape

NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" '
      'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"')

TEXT_W = 8838  # ancho útil en twips (carta, márgenes izq. 4 cm y der. 2 cm)


def esc(t):
    return escape(t)


# ----------------------------------------------------------------------------- runs
def run(text, b=False, i=False, sub=False, sup=False, sz=None, extra="", hl=False, code=False):
    text = text.replace("\x01", "/").replace("\x03", "")
    rpr = ""
    if code:
        rpr += '<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Consolas"/>'
    if b:
        rpr += "<w:b/>"
    if i:
        rpr += "<w:i/>"
    if sz:
        rpr += f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>'
    if hl:
        rpr += '<w:highlight w:val="yellow"/>'
    if sub:
        rpr += '<w:vertAlign w:val="subscript"/>'
    if sup:
        rpr += '<w:vertAlign w:val="superscript"/>'
    rpr += extra
    rpr = f"<w:rPr>{rpr}</w:rPr>" if rpr else ""
    partes = text.split("\n")
    cont = '<w:br/>'.join(f'<w:t xml:space="preserve">{esc(t)}</w:t>' for t in partes)
    return f'<w:r>{rpr}{cont}</w:r>'


_TOK = re.compile(r"(\*\*|//|_\{|\^\{|\}|\{\{fn\}\}|==|`)")


def inline(text, b=False, i=False, sz=None, fn_id=None):
    out = []
    text = text.replace("://", ":\x01\x01")  # las URL no deben activar la cursiva
    st = {"b": b, "i": i, "sub": False, "sup": False, "hl": False, "code": False}
    for tok in _TOK.split(text):
        if tok == "":
            continue
        if tok == "**":
            st["b"] = not st["b"]
        elif tok == "//":
            st["i"] = not st["i"]
        elif tok == "==":
            st["hl"] = not st["hl"]
        elif tok == "`":
            st["code"] = not st["code"]
        elif tok == "_{":
            st["sub"] = True
        elif tok == "^{":
            st["sup"] = True
        elif tok == "}":
            if st["sub"]:
                st["sub"] = False
            elif st["sup"]:
                st["sup"] = False
            else:
                out.append(run("}", **{k: st[k] for k in ("b", "i", "hl", "code")}, sz=sz))
        elif tok == "{{fn}}":
            out.append(f'<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/></w:rPr><w:footnoteReference w:id="{fn_id}"/></w:r>')
        else:
            out.append(run(tok, st["b"], st["i"], st["sub"], st["sup"], sz, hl=st["hl"], code=st["code"]))
    return "".join(out)


def plain(text):
    """Texto sin marcado (para buscar en el PDF o en la TOC)."""
    t = _TOK.sub("", text)
    return t.replace("\x01", "/").replace("\x03", "")


# ----------------------------------------------------------------------------- párrafos
def para(content_xml, style=None, jc=None, ppr_extra="", keep_next=False, page_break_before=False):
    ppr = ""
    if style:
        ppr += f'<w:pStyle w:val="{style}"/>'
    if keep_next:
        ppr += "<w:keepNext/>"
    if page_break_before:
        ppr += "<w:pageBreakBefore/>"
    ppr += ppr_extra
    if jc:
        ppr += f'<w:jc w:val="{jc}"/>'
    ppr = f"<w:pPr>{ppr}</w:pPr>" if ppr else ""
    return f"<w:p>{ppr}{content_xml}</w:p>"


def field(instr, cached, rpr=""):
    r = f"<w:rPr>{rpr}</w:rPr>" if rpr else ""
    return (f'<w:r>{r}<w:fldChar w:fldCharType="begin"/></w:r><w:r>{r}<w:instrText xml:space="preserve"> {instr} </w:instrText></w:r>'
            f'<w:r>{r}<w:fldChar w:fldCharType="separate"/></w:r><w:r>{r}<w:t>{esc(str(cached))}</w:t></w:r><w:r>{r}<w:fldChar w:fldCharType="end"/></w:r>')


class Bookmarks:
    def __init__(self):
        self.n = 0

    def wrap(self, name, inner):
        self.n += 1
        return f'<w:bookmarkStart w:id="{self.n}" w:name="{name}"/>{inner}<w:bookmarkEnd w:id="{self.n}"/>'


# ----------------------------------------------------------------------------- tablas
def tabla(header, rows, widths, aligns=None, sz=20, bold_cells=None, fn_cells=None, header_fill="D9D9D9", keep=None, row_fill=None, bold_rows=None):
    """header: lista de str; rows: lista de listas de str (con marcado); widths: twips; aligns: 'left'|'center'|'right'
    por columna. bold_cells: conjunto de (fila, col) en negrita. fn_cells: dict {(fila, col): fn_id}."""
    aligns = aligns or ["left"] * len(widths)
    bold_cells = bold_cells or set()
    fn_cells = fn_cells or {}
    row_fill = row_fill or {}
    bold_rows = bold_rows or set()
    tw = sum(widths)
    bd = "".join(f'<w:{s} w:val="single" w:sz="4" w:space="0" w:color="000000"/>' for s in ("top", "left", "bottom", "right", "insideH", "insideV"))
    x = [f'<w:tbl><w:tblPr><w:tblW w:w="{tw}" w:type="dxa"/><w:jc w:val="center"/><w:tblBorders>{bd}</w:tblBorders>'
         f'<w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="40" w:type="dxa"/><w:left w:w="80" w:type="dxa"/>'
         f'<w:bottom w:w="40" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar></w:tblPr>'
         f'<w:tblGrid>{"".join(f"<w:gridCol w:w=\"{w}\"/>" for w in widths)}</w:tblGrid>']

    keep = (len(rows) <= 9) if keep is None else keep

    def celda(txt, w, al, bold, fill=None, fn=None, kn=False):
        shd = f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/>' if fill else ""
        if fn is not None and "{{fn}}" not in txt:
            txt = txt + "{{fn}}"
        p = para(inline(txt, b=bold, sz=sz, fn_id=fn), style="TableText", jc=al, keep_next=kn)
        return f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{shd}<w:vAlign w:val="center"/></w:tcPr>{p}</w:tc>'

    if header is not None:
        x.append('<w:tr><w:trPr><w:cantSplit/><w:tblHeader/></w:trPr>' + "".join(
            celda(h, w, "center", True, header_fill, None, keep) for h, w in zip(header, widths)) + "</w:tr>")
    for ri, row in enumerate(rows):
        cells = []
        for ci, (c, w, al) in enumerate(zip(row, widths, aligns)):
            cells.append(celda(c, w, al, (ri, ci) in bold_cells or ri in bold_rows, row_fill.get(ri), fn_cells.get((ri, ci)), keep and ri < len(rows) - 1))
        x.append('<w:tr><w:trPr><w:cantSplit/></w:trPr>' + "".join(cells) + "</w:tr>")
    x.append("</w:tbl>")
    return "".join(x)


# ----------------------------------------------------------------------------- imágenes
def png_size(path):
    with open(path, "rb") as fh:
        d = fh.read(32)
    return struct.unpack(">II", d[16:24])


def imagen(rid, path, ancho_cm, idn, nombre, descr):
    w, h = png_size(path)
    cx = int(ancho_cm * 360000)
    cy = int(cx * h / w)
    return (f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
            f'<wp:docPr id="{idn}" name="{esc(nombre)}" descr="{esc(descr)}"/><wp:cNvGraphicFramePr>'
            f'<a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr><a:graphic>'
            f'<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic><pic:nvPicPr>'
            f'<pic:cNvPr id="{idn}" name="{esc(nombre)}"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill>'
            f'<a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm>'
            f'<a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
            f'</pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>')


# ----------------------------------------------------------------------------- ecuaciones (OMML)
MATH_RPR = '<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr>'


def mr(t, up=False):
    sty = '<m:rPr><m:sty m:val="p"/></m:rPr>' if up else ""
    return f'<m:r>{sty}{MATH_RPR}<m:t xml:space="preserve">{esc(t)}</m:t></m:r>'


def msub(base, sub):
    return f"<m:sSub><m:e>{base}</m:e><m:sub>{sub}</m:sub></m:sSub>"


def msup(base, sup):
    return f"<m:sSup><m:e>{base}</m:e><m:sup>{sup}</m:sup></m:sSup>"


def mbar(e):
    return f'<m:bar><m:barPr><m:pos m:val="top"/></m:barPr><m:e>{e}</m:e></m:bar>'


def mrad(e):
    return f'<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/><m:e>{e}</m:e></m:rad>'


def mfrac(n, d):
    return f"<m:f><m:num>{n}</m:num><m:den>{d}</m:den></m:f>"


def mpar(e):
    return f"<m:d><m:dPr><m:begChr m:val=\"(\"/><m:endChr m:val=\")\"/></m:dPr><m:e>{e}</m:e></m:d>"


def mabs(e):
    return f'<m:d><m:dPr><m:begChr m:val="|"/><m:endChr m:val="|"/></m:dPr><m:e>{e}</m:e></m:d>'


def msum(lo, hi, body):
    return (f'<m:nary><m:naryPr><m:chr m:val="∑"/><m:limLoc m:val="undOvr"/></m:naryPr><m:sub>{lo}</m:sub><m:sup>{hi}</m:sup>'
            f"<m:e>{body}</m:e></m:nary>")


def ecuacion_centrada(omml):
    """Párrafo con la ecuación OMML (display) centrada y sin número."""
    ppr = '<w:spacing w:before="120" w:after="120" w:line="276" w:lineRule="auto"/>'
    return para(f"<m:oMathPara><m:oMathParaPr><m:jc m:val=\"center\"/></m:oMathParaPr><m:oMath>{omml}</m:oMath></m:oMathPara>", ppr_extra=ppr)


def ecuacion(omml, numero):
    """Párrafo con la ecuación centrada y el número a la derecha (tabulaciones)."""
    ppr = (f'<w:tabs><w:tab w:val="center" w:pos="{TEXT_W // 2}"/><w:tab w:val="right" w:pos="{TEXT_W}"/></w:tabs>'
           '<w:spacing w:before="120" w:after="120" w:line="276" w:lineRule="auto"/>')
    body = f'<w:r><w:tab/></w:r><m:oMath>{omml}</m:oMath><w:r><w:tab/></w:r>' + run(f"({numero})")
    return para(body, style="Ecuacion", ppr_extra=ppr)


# ----------------------------------------------------------------------------- empaquetado
def zip_docx(path, parts, media):
    """parts: dict nombre→str; media: dict nombre→ruta."""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", parts.pop("[Content_Types].xml"))
        for k, v in parts.items():
            z.writestr(k, v)
        for k, p in media.items():
            z.write(p, k)
