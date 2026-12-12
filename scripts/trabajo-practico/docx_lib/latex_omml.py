"""Convierte el subconjunto de LaTeX que usa el informe final del trabajo práctico en ecuaciones OMML (Word).

Copia ampliada de talleres/taller-01-fabrica-concentrado/codigo/analisis/latex_omml.py. Cubre: letras y números,
+ - = , ( ) [ ], subíndices y superíndices (_x, _{..}, ^x, ^{..}), \\frac, \\sqrt, \\int y \\sum con límites, \\left( ... \\right),
\\bar y, \\text{..}, \\mathrm{..}, \\operatorname{..}, funciones (\\exp \\ln \\coth \\sinh), pares |...|, letras griegas, relaciones
(\\le \\ne \\sim \\propto \\Rightarrow), \\infty, \\dots, espacios (\\, \\! \\; \\quad \\qquad «\\ »), \\{ \\} y {,}.
Lo que no reconoce lanza ValueError (para que el generador lo avise y lo deje como texto)."""
import re
from xml.sax.saxutils import escape

MATH_RPR = '<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr>'
GRIEGAS = {"alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "varepsilon": "ε", "epsilon": "ε", "sigma": "σ", "mu": "μ",
           "tau": "τ", "pi": "π", "omega": "ω", "lambda": "λ", "chi": "χ", "Delta": "Δ", "neq": "≠", "ne": "≠", "le": "≤", "leq": "≤",
           "ge": "≥", "geq": "≥", "sim": "∼", "propto": "∝", "Rightarrow": "⇒", "infty": "∞", "dots": "…", "cdot": "·",
           "pm": "±", "times": "×"}
FUNCIONES = {"exp", "ln", "coth", "sinh", "sech", "sin", "cos", "log"}
ESPACIOS = {"qquad": "  ", "quad": " ", ",": " ", ";": " ", "!": ""}
SIMBOLOS = {"{": "{", "}": "}", " ": " "}


def _run(t, normal=False, plano=False):
    sty = "<m:rPr><m:nor/></m:rPr>" if normal else ('<m:rPr><m:sty m:val="p"/></m:rPr>' if plano else "")
    return f'<m:r>{sty}{MATH_RPR}<m:t xml:space="preserve">{escape(t)}</m:t></m:r>'


class _P:
    def __init__(self, s):
        self.s, self.i = s, 0

    def fin(self):
        return self.i >= len(self.s)

    def mira(self, lit):
        return self.s.startswith(lit, self.i)

    def salta(self):
        while not self.fin() and self.s[self.i] == " ":
            self.i += 1

    def seq(self, hasta=None):
        """Lee átomos hasta el cierre `hasta` ('}' , '\\right', '|' o None). Devuelve lista de ('r', texto) o ('x', xml)."""
        out = []
        while not self.fin():
            if hasta == "}" and self.mira("}"):
                break
            if hasta == "\\right" and self.mira("\\right"):
                break
            if hasta == "|" and self.mira("|"):
                break
            if hasta == "+-" and (self.mira("+") or self.mira("-") or self.mira("\\qquad") or self.mira(",") or self.mira("=")):
                break
            if hasta == "+-" and self.mira("\\right"):
                break
            a = self.atomo()
            if a is not None:
                out.append(a)
        return out

    def atomo(self):
        s = self.s
        c = s[self.i]
        if c == " ":
            self.i += 1
            return None
        if self.mira("{,}"):
            self.i += 3
            return ("r", ",")
        if c == "{":
            self.i += 1
            partes = self.seq("}")
            self.i += 1  # }
            base = ("x", self.xml(partes))
        elif c == "|":
            # par de barras: |...| como delimitador (para que el superíndice cuelgue del grupo completo)
            self.i += 1
            interior = self.seq("|")
            self.espera("|")
            base = ("x", f'<m:d><m:dPr><m:begChr m:val="|"/><m:endChr m:val="|"/></m:dPr><m:e>{self.xml(interior)}</m:e></m:d>')
        elif c == "\\":
            m = re.match(r"\\([A-Za-z]+|[,;!{} ])", s[self.i:])
            if not m:
                raise ValueError(f"comando no reconocido en {s[self.i:self.i+12]!r}")
            nombre = m[1]
            self.i += len(m[0])
            if nombre in GRIEGAS:
                base = ("r", GRIEGAS[nombre])
            elif nombre in ESPACIOS:
                return ("r", ESPACIOS[nombre])
            elif nombre in SIMBOLOS:
                base = ("r", SIMBOLOS[nombre])
            elif nombre in FUNCIONES:
                base = ("x", _run(nombre, plano=True))
            elif nombre in ("text", "mathrm", "operatorname"):
                self.salta()
                self.espera("{")
                j = s.index("}", self.i)
                txt = s[self.i:j]
                self.i = j + 1
                if nombre == "text":
                    return ("x", _run(txt, normal=True))
                base = ("x", _run(txt, plano=True))
            elif nombre == "bar":
                self.salta()
                letra = s[self.i]
                self.i += 1
                base = ("x", f'<m:bar><m:barPr><m:pos m:val="top"/></m:barPr><m:e>{_run(letra)}</m:e></m:bar>')
            elif nombre == "hat":
                self.salta()
                letra = s[self.i]
                self.i += 1
                base = ("x", f'<m:acc><m:accPr><m:chr m:val="̂"/></m:accPr><m:e>{_run(letra)}</m:e></m:acc>')
            elif nombre == "frac":
                self.salta()
                num = self.argumento()
                self.salta()
                den = self.argumento()
                base = ("x", f"<m:f><m:num>{self.xml(num)}</m:num><m:den>{self.xml(den)}</m:den></m:f>")
            elif nombre == "sqrt":
                self.salta()
                rad = self.argumento()
                base = ("x", f'<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/><m:e>{self.xml(rad)}</m:e></m:rad>')
            elif nombre == "left":
                ab = s[self.i]
                self.i += 1
                interior = self.seq("\\right")
                self.espera("\\right")
                cer = s[self.i]
                self.i += 1
                base = ("x", f'<m:d><m:dPr><m:begChr m:val="{ab}"/><m:endChr m:val="{cer}"/></m:dPr><m:e>{self.xml(interior)}</m:e></m:d>')
            elif nombre in ("sum", "int"):
                lo, hi = self.scripts_nary()
                cuerpo = self.seq("+-") if nombre == "sum" else self.seq(None)
                sub = f"<m:sub>{self.xml(lo)}</m:sub>" if lo else ""
                sup = f"<m:sup>{self.xml(hi)}</m:sup>" if hi else ""
                ocultar = ("" if lo else '<m:subHide m:val="1"/>') + ("" if hi else '<m:supHide m:val="1"/>')
                chr_ = "∑" if nombre == "sum" else "∫"
                loc = "undOvr" if nombre == "sum" else "subSup"
                return ("x", f'<m:nary><m:naryPr><m:chr m:val="{chr_}"/><m:limLoc m:val="{loc}"/>{ocultar}</m:naryPr>{sub or "<m:sub/>"}{sup or "<m:sup/>"}'
                             f"<m:e>{self.xml(cuerpo)}</m:e></m:nary>")
            else:
                raise ValueError(f"comando no reconocido: \\{nombre}")
        else:
            self.i += 1
            if c == "-":
                c = "−"
            base = ("r", c)
        # scripts
        lo = hi = None
        while not self.fin() and self.s[self.i] in "_^":
            t = self.s[self.i]
            self.i += 1
            arg = self.argumento()
            if t == "_":
                lo = arg
            else:
                hi = arg
        if lo is None and hi is None:
            return base
        b = self.xml([base])
        if lo is not None and hi is not None:
            return ("x", f"<m:sSubSup><m:e>{b}</m:e><m:sub>{self.xml(lo)}</m:sub><m:sup>{self.xml(hi)}</m:sup></m:sSubSup>")
        if lo is not None:
            return ("x", f"<m:sSub><m:e>{b}</m:e><m:sub>{self.xml(lo)}</m:sub></m:sSub>")
        return ("x", f"<m:sSup><m:e>{b}</m:e><m:sup>{self.xml(hi)}</m:sup></m:sSup>")

    def scripts_nary(self):
        lo = hi = None
        while not self.fin() and self.s[self.i] in "_^":
            t = self.s[self.i]
            self.i += 1
            arg = self.argumento()
            if t == "_":
                lo = arg
            else:
                hi = arg
        return lo, hi

    def argumento(self):
        if self.s[self.i] == "{":
            self.i += 1
            p = self.seq("}")
            self.i += 1
            return p
        if self.s[self.i] == "\\":
            a = self.atomo_simple()
            return [a]
        c = self.s[self.i]
        self.i += 1
        return [("r", "−" if c == "-" else c)]

    def atomo_simple(self):
        """Un solo comando como argumento sin llaves (p. ej. ^\\infty): sin scripts propios."""
        m = re.match(r"\\([A-Za-z]+)", self.s[self.i:])
        if not m or m[1] not in GRIEGAS:
            raise ValueError(f"argumento no reconocido en {self.s[self.i:self.i+12]!r}")
        self.i += len(m[0])
        return ("r", GRIEGAS[m[1]])

    def espera(self, lit):
        if not self.mira(lit):
            raise ValueError(f"se esperaba {lit!r} en {self.s[self.i:self.i+12]!r}")
        self.i += len(lit)

    @staticmethod
    def xml(partes):
        out, buf = [], ""
        for tipo, v in partes:
            if tipo == "r":
                buf += v
            else:
                if buf:
                    out.append(_run(buf))
                    buf = ""
                out.append(v)
        if buf:
            out.append(_run(buf))
        return "".join(out)


def latex_a_omml(latex):
    p = _P(latex.strip())
    partes = p.seq(None)
    if not p.fin():
        raise ValueError("sobró texto sin convertir")
    return _P.xml(partes)


def latex_a_omml_filas(latex):
    """Como latex_a_omml, pero si la expresión trae \\qquad la reparte en filas (matriz de ecuaciones) para que quepa en la página."""
    trozos = [t.strip() for t in latex.split("\\qquad") if t.strip()]
    if len(trozos) == 1:
        return latex_a_omml(latex)
    filas = "".join(f"<m:e>{latex_a_omml(t)}</m:e>" for t in trozos)
    return f'<m:eqArr><m:eqArrPr><m:maxDist m:val="1"/></m:eqArrPr>{filas}</m:eqArr>'
