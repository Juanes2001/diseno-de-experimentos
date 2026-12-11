"""Copia adaptada de talleres/taller-01-fabrica-concentrado/codigo/analisis/docx_lib/docbase.py (a su vez de
scripts/tema-06/informe-caso/docbase.py). Aquí se agrega el estilo «Codigo» para las salidas de texto.
Clase Doc: acumula el cuerpo del informe, registra títulos, tablas y figuras, y empaqueta el .docx."""
import json
import os

import ooxml as X
from ooxml import esc, inline, para, run, field, tabla, TEXT_W

W_NS = X.NS

TABLAS = []   # claves en orden de aparición (se llena en contenido)
FIGURAS = []


def num_tabla(key):
    return TABLAS.index(key) + 1


def num_figura(key):
    return FIGURAS.index(key) + 1


def T(key):
    return f"Tabla {num_tabla(key)}"


def F(key):
    return f"Figura {num_figura(key)}"


class Doc:
    def __init__(self, paginas=None):
        self.body = []
        self.heads = []      # (nivel, texto, marcador)
        self.tab_reg = []    # (clave, titulo, marcador)
        self.fig_reg = []
        self.bm = X.Bookmarks()
        self.paginas = paginas or {}
        self.media = {}      # nombre en el zip → ruta
        self.rels = []       # (rid, tipo, destino)
        self.nums = []       # numId de listas numeradas
        self.footnotes = []  # textos
        self._idn = 100
        self._nh = 0

    # ------------------------------------------------------------ texto
    def add(self, xml):
        self.body.append(xml)

    def p(self, texto, style=None, jc=None, **kw):
        self.add(para(inline(texto, fn_id=kw.pop("fn_id", None)), style=style, jc=jc, **kw))

    def h(self, nivel, texto, prelim=False, pb=False):
        self._nh += 1
        name = f"_Toc{self._nh:05d}"
        self.heads.append((nivel, texto, name))
        self.add(para(self.bm.wrap(name, inline(texto)), style=f"Heading{nivel}", page_break_before=pb))

    def prelim_title(self, texto):
        self.add(para(run(texto), style="TituloPrelim"))

    def bullets(self, items):
        for it in items:
            self.add(para(inline(it), style="ListParagraph", ppr_extra='<w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr>'))

    def numbered(self, items, start=1):
        nid = 10 + len(self.nums)
        self.nums.append((nid, start))
        for it in items:
            self.add(para(inline(it), style="ListParagraph", ppr_extra=f'<w:numPr><w:ilvl w:val="0"/><w:numId w:val="{nid}"/></w:numPr>'))

    def eq(self, omml, numero):
        self.add(X.ecuacion(omml, numero))

    # ------------------------------------------------------------ pies de nota
    def footnote(self, texto):
        self.footnotes.append(texto)
        return len(self.footnotes)  # id real = n (los separadores son -1 y 0)

    # ------------------------------------------------------------ tablas y figuras
    def _caption(self, etiqueta, n, titulo, marcador):
        inner = run(f"{etiqueta} ", b=True) + field(f"SEQ {etiqueta} \\* ARABIC", n, "<w:b/>") + run(". ", b=True) + inline(titulo)
        return para(self.bm.wrap(marcador, inner), style="Caption", keep_next=True)

    def tabla(self, key, titulo, header, rows, widths, aligns=None, fuente="elaboración propia.", notas=None, **kw):
        n = len(self.tab_reg) + 1
        assert TABLAS[n - 1] == key, f"orden de tablas: se esperaba {TABLAS[n-1]} y llegó {key}"
        marcador = f"_RefTab{n:03d}"
        self.tab_reg.append((key, titulo, marcador))
        self.add(self._caption("Tabla", n, titulo, marcador))
        self.add(tabla(header, rows, widths, aligns, **kw))
        for nt in (notas or []):
            self.add(para(inline(nt), style="Fuente"))
        self.add(para(inline(f"Fuente: {fuente}"), style="Fuente"))

    def figura(self, key, titulo, ruta, ancho_cm, fuente="elaboración propia.", descr=""):
        n = len(self.fig_reg) + 1
        assert FIGURAS[n - 1] == key, f"orden de figuras: se esperaba {FIGURAS[n-1]} y llegó {key}"
        marcador = f"_RefFig{n:03d}"
        self.fig_reg.append((key, titulo, marcador))
        self._idn += 1
        rid = f"rIdImg{n}"
        nombre = f"media/figura{n}.png"
        self.media["word/" + nombre] = ruta
        self.rels.append((rid, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image", nombre))
        self.add(self._caption("Figura", n, titulo, marcador))
        self.add(para(X.imagen(rid, ruta, ancho_cm, self._idn, f"Figura {n}", descr or titulo), jc="center", keep_next=True,
                      ppr_extra='<w:spacing w:before="60" w:after="60" w:line="240" w:lineRule="auto"/>'))
        self.add(para(inline(f"Fuente: {fuente}"), style="Fuente"))

    # ------------------------------------------------------------ tabla de contenido y listas
    def toc_xml(self):
        """TOC con resultado en caché: títulos de nivel 1 a 3 con su página."""
        items = [h for h in self.heads if h[0] <= 3]
        out = []
        for k, (nivel, texto, marc) in enumerate(items):
            pg = self.paginas.get(f"h:{marc}", "0")
            first = ""
            if k == 0:
                first = ('<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> TOC \\o "1-3" \\h \\z \\u </w:instrText></w:r>'
                         '<w:r><w:fldChar w:fldCharType="separate"/></w:r>')
            link = (f'<w:hyperlink w:anchor="{marc}" w:history="1">{inline(texto)}<w:r><w:tab/></w:r>'
                    f'{field(f"PAGEREF {marc} \\h", pg)}</w:hyperlink>')
            last = '<w:r><w:fldChar w:fldCharType="end"/></w:r>' if k == len(items) - 1 else ""
            out.append(para(first + link + last, style=f"TOC{nivel}"))
        return "".join(out)

    def lista_xml(self, etiqueta, reg, clave_pag):
        out = []
        for k, (key, titulo, marc) in enumerate(reg):
            pg = self.paginas.get(f"{clave_pag}:{key}", "0")
            first = ""
            if k == 0:
                first = (f'<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> TOC \\h \\z \\c "{etiqueta}" </w:instrText></w:r>'
                         '<w:r><w:fldChar w:fldCharType="separate"/></w:r>')
            link = (f'<w:hyperlink w:anchor="{marc}" w:history="1">{run(f"{etiqueta} {k+1}. ")}{inline(titulo)}<w:r><w:tab/></w:r>'
                    f'{field(f"PAGEREF {marc} \\h", pg)}</w:hyperlink>')
            last = '<w:r><w:fldChar w:fldCharType="end"/></w:r>' if k == len(reg) - 1 else ""
            out.append(para(first + link + last, style="TableofFigures"))
        return "".join(out)

    # ------------------------------------------------------------ ensamblado
    def ensamblar(self, ruta, estilos, titulo_doc, autores):
        body = "".join(self.body)
        body = body.replace("@@TOC@@", self.toc_xml()).replace("@@LT@@", self.lista_xml("Tabla", self.tab_reg, "t")).replace(
            "@@LF@@", self.lista_xml("Figura", self.fig_reg, "f"))
        sect = ('<w:sectPr><w:footerReference w:type="default" r:id="rIdFtr1"/><w:footerReference w:type="first" r:id="rIdFtr2"/>'
                '<w:footnotePr><w:numFmt w:val="decimal"/></w:footnotePr>'
                '<w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="1701" w:right="1134" w:bottom="1701" w:left="2268" '
                'w:header="709" w:footer="709" w:gutter="0"/><w:titlePg/></w:sectPr>')
        document = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document {W_NS}><w:body>{body}{sect}</w:body></w:document>'
        # footnotes
        fns = [f'<w:footnote w:type="separator" w:id="-1"><w:p><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr><w:r><w:separator/></w:r></w:p></w:footnote>',
               f'<w:footnote w:type="continuationSeparator" w:id="0"><w:p><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr><w:r><w:continuationSeparator/></w:r></w:p></w:footnote>']
        for i, t in enumerate(self.footnotes, 1):
            fns.append(f'<w:footnote w:id="{i}"><w:p><w:pPr><w:pStyle w:val="FootnoteText"/></w:pPr>'
                       f'<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/></w:rPr><w:footnoteRef/></w:r>{run(" ")}{inline(t)}</w:p></w:footnote>')
        footnotes = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:footnotes {W_NS}>{"".join(fns)}</w:footnotes>'
        # numeración
        absb = ('<w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="hybridMultilevel"/><w:lvl w:ilvl="0"><w:start w:val="1"/>'
                '<w:numFmt w:val="bullet"/><w:lvlText w:val="•"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="567" w:hanging="283"/></w:pPr>'
                '<w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial" w:hint="default"/></w:rPr></w:lvl></w:abstractNum>'
                '<w:abstractNum w:abstractNumId="1"><w:multiLevelType w:val="hybridMultilevel"/><w:lvl w:ilvl="0"><w:start w:val="1"/>'
                '<w:numFmt w:val="decimal"/><w:lvlText w:val="%1."/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="567" w:hanging="425"/></w:pPr></w:lvl></w:abstractNum>')
        nums = '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>'
        for nid, st0 in self.nums:
            nums += (f'<w:num w:numId="{nid}"><w:abstractNumId w:val="1"/><w:lvlOverride w:ilvl="0"><w:startOverride w:val="{st0}"/></w:lvlOverride></w:num>')
        numbering = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:numbering {W_NS}>{absb}{nums}</w:numbering>'
        footer1 = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr {W_NS}>'
                   f'{para(field("PAGE", "2"), style="Footer", jc="center")}</w:ftr>')
        footer2 = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr {W_NS}>{para("", style="Footer")}</w:ftr>'
        settings = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:settings {W_NS}><w:zoom w:percent="100"/>'
                    '<w:defaultTabStop w:val="709"/><w:characterSpacingControl w:val="doNotCompress"/>'
                    '<w:footnotePr><w:footnote w:id="-1"/><w:footnote w:id="0"/></w:footnotePr>'
                    '<w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat>'
                    '<m:mathPr><m:mathFont m:val="Cambria Math"/></m:mathPr><w:themeFontLang w:val="es-CO"/></w:settings>')
        rels = [("rId1", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles", "styles.xml"),
                ("rId2", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering", "numbering.xml"),
                ("rId3", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/footnotes", "footnotes.xml"),
                ("rId4", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings", "settings.xml"),
                ("rIdFtr1", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer", "footer1.xml"),
                ("rIdFtr2", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer", "footer2.xml")] + self.rels
        doc_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                    + "".join(f'<Relationship Id="{i}" Type="{t}" Target="{d}"/>' for i, t, d in rels) + "</Relationships>")
        ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
              '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
              '<Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/>'
              '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
              '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
              '<Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>'
              '<Override PartName="/word/footnotes.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footnotes+xml"/>'
              '<Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>'
              '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
              '<Override PartName="/word/footer2.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
              '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
              '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/></Types>')
        root_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                     '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
                     '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
                     '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/></Relationships>')
        core = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
                'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
                f'<dc:title>{esc(titulo_doc)}</dc:title><dc:creator>{esc(autores)}</dc:creator><dc:language>es-CO</dc:language></cp:coreProperties>')
        app = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
               '<Application>Python (OOXML generado a mano)</Application></Properties>')
        parts = {"[Content_Types].xml": ct, "_rels/.rels": root_rels, "word/document.xml": document, "word/_rels/document.xml.rels": doc_rels,
                 "word/styles.xml": estilos, "word/numbering.xml": numbering, "word/footnotes.xml": footnotes, "word/settings.xml": settings,
                 "word/footer1.xml": footer1, "word/footer2.xml": footer2, "docProps/core.xml": core, "docProps/app.xml": app}
        X.zip_docx(ruta, parts, self.media)


def estilos_xml():
    def st(sid, name, based="Normal", nxt=None, ppr="", rpr="", typ="paragraph", extra=""):
        b = f'<w:basedOn w:val="{based}"/>' if based else ""
        n = f'<w:next w:val="{nxt}"/>' if nxt else ""
        return (f'<w:style w:type="{typ}" w:styleId="{sid}"><w:name w:val="{name}"/>{b}{n}{extra}<w:qFormat/>'
                f'<w:pPr>{ppr}</w:pPr><w:rPr>{rpr}</w:rPr></w:style>')
    sp_t = '<w:spacing w:before="0" w:after="60" w:line="240" w:lineRule="auto"/>'
    s = [
        '<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:eastAsia="Arial" w:cs="Arial"/><w:sz w:val="24"/><w:szCs w:val="24"/>'
        '<w:lang w:val="es-CO" w:eastAsia="es-CO" w:bidi="ar-SA"/></w:rPr></w:rPrDefault><w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="360" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>',
        '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/><w:pPr><w:jc w:val="both"/></w:pPr></w:style>',
        '<w:style w:type="character" w:default="1" w:styleId="DefaultParagraphFont"><w:name w:val="Default Paragraph Font"/><w:uiPriority w:val="1"/><w:semiHidden/></w:style>',
        st("Heading1", "heading 1", nxt="Normal", ppr='<w:keepNext/><w:keepLines/><w:spacing w:before="360" w:after="240" w:line="276" w:lineRule="auto"/><w:jc w:val="left"/><w:outlineLvl w:val="0"/>', rpr='<w:b/><w:bCs/><w:caps/><w:sz w:val="24"/>'),
        st("Heading2", "heading 2", nxt="Normal", ppr='<w:keepNext/><w:keepLines/><w:spacing w:before="280" w:after="120" w:line="276" w:lineRule="auto"/><w:jc w:val="left"/><w:outlineLvl w:val="1"/>', rpr='<w:caps/><w:sz w:val="24"/>'),
        st("Heading3", "heading 3", nxt="Normal", ppr='<w:keepNext/><w:keepLines/><w:spacing w:before="200" w:after="100" w:line="276" w:lineRule="auto"/><w:jc w:val="left"/><w:outlineLvl w:val="2"/>', rpr='<w:b/><w:bCs/><w:sz w:val="24"/>'),
        st("Heading4", "heading 4", nxt="Normal", ppr='<w:keepNext/><w:keepLines/><w:spacing w:before="160" w:after="80" w:line="276" w:lineRule="auto"/><w:jc w:val="left"/><w:outlineLvl w:val="3"/>', rpr='<w:i/><w:iCs/><w:sz w:val="24"/>'),
        st("TituloPrelim", "Título preliminar", nxt="Normal", ppr='<w:keepNext/><w:pageBreakBefore/><w:spacing w:before="0" w:after="240" w:line="276" w:lineRule="auto"/><w:jc w:val="left"/>', rpr='<w:b/><w:bCs/><w:caps/>'),
        st("Portada", "Portada", ppr='<w:spacing w:before="0" w:after="0" w:line="276" w:lineRule="auto"/><w:jc w:val="center"/>'),
        st("TOC1", "toc 1", nxt="Normal", ppr=f'<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="{TEXT_W}"/></w:tabs><w:spacing w:before="70" w:after="10" w:line="240" w:lineRule="auto"/><w:jc w:val="left"/>', rpr='<w:b/><w:sz w:val="21"/>'),
        st("TOC2", "toc 2", nxt="Normal", ppr=f'<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="{TEXT_W}"/></w:tabs><w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/><w:ind w:left="284"/><w:jc w:val="left"/>', rpr='<w:sz w:val="20"/>'),
        st("TOC3", "toc 3", nxt="Normal", ppr=f'<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="{TEXT_W}"/></w:tabs><w:spacing w:before="0" w:after="20" w:line="240" w:lineRule="auto"/><w:ind w:left="567"/><w:jc w:val="left"/>', rpr='<w:sz w:val="20"/>'),
        st("TableofFigures", "table of figures", nxt="Normal", ppr=f'<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="{TEXT_W}"/></w:tabs><w:spacing w:before="0" w:after="80" w:line="240" w:lineRule="auto"/><w:ind w:left="567" w:hanging="567"/><w:jc w:val="left"/>', rpr='<w:sz w:val="21"/>'),
        st("TableText", "Texto de tabla", ppr=sp_t, rpr='<w:sz w:val="20"/><w:szCs w:val="20"/>'),
        st("Caption", "caption", nxt="Normal", ppr='<w:keepNext/><w:spacing w:before="240" w:after="80" w:line="240" w:lineRule="auto"/><w:jc w:val="left"/>', rpr='<w:sz w:val="22"/><w:szCs w:val="22"/>'),
        st("Fuente", "Fuente de tabla o figura", ppr='<w:spacing w:before="40" w:after="200" w:line="240" w:lineRule="auto"/><w:jc w:val="left"/>', rpr='<w:sz w:val="20"/><w:szCs w:val="20"/>'),
        st("Codigo", "Salida de texto", ppr='<w:keepLines/><w:pBdr><w:top w:val="single" w:sz="4" w:space="3" w:color="BFBFBF"/><w:left w:val="single" w:sz="4" w:space="4" w:color="BFBFBF"/><w:bottom w:val="single" w:sz="4" w:space="3" w:color="BFBFBF"/><w:right w:val="single" w:sz="4" w:space="4" w:color="BFBFBF"/></w:pBdr><w:shd w:val="clear" w:color="auto" w:fill="F3F3F0"/><w:spacing w:before="80" w:after="200" w:line="240" w:lineRule="auto"/><w:ind w:left="113" w:right="113"/><w:jc w:val="left"/>', rpr='<w:sz w:val="15"/><w:szCs w:val="15"/>'),
        st("Ecuacion", "Ecuación", ppr='<w:spacing w:before="120" w:after="120" w:line="276" w:lineRule="auto"/><w:jc w:val="left"/>'),
        st("ListParagraph", "List Paragraph", ppr='<w:spacing w:after="80"/>'),
        st("Referencia", "Referencia", ppr='<w:spacing w:before="0" w:after="140" w:line="276" w:lineRule="auto"/><w:ind w:left="567" w:hanging="567"/><w:jc w:val="left"/>'),
        st("Footer", "footer", ppr='<w:spacing w:after="0" w:line="240" w:lineRule="auto"/>', rpr='<w:sz w:val="22"/>'),
        st("FootnoteText", "footnote text", ppr='<w:spacing w:after="0" w:line="240" w:lineRule="auto"/><w:jc w:val="both"/>', rpr='<w:sz w:val="20"/><w:szCs w:val="20"/>'),
        '<w:style w:type="character" w:styleId="FootnoteReference"><w:name w:val="footnote reference"/><w:basedOn w:val="DefaultParagraphFont"/><w:rPr><w:vertAlign w:val="superscript"/></w:rPr></w:style>',
        '<w:style w:type="table" w:default="1" w:styleId="TableNormal"><w:name w:val="Normal Table"/><w:uiPriority w:val="99"/><w:semiHidden/><w:tblPr><w:tblInd w:w="0" w:type="dxa"/>'
        '<w:tblCellMar><w:top w:w="0" w:type="dxa"/><w:left w:w="108" w:type="dxa"/><w:bottom w:w="0" w:type="dxa"/><w:right w:w="108" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>',
    ]
    return f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles {W_NS}>{"".join(s)}</w:styles>'
