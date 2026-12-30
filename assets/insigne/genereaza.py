#!/usr/bin/env python3
"""Desenează rândul de insigne al fiecărei aplicații, toate la aceeași mărime.

    pip install fonttools
    python assets/insigne/genereaza.py                    toate insignele
    python assets/insigne/genereaza.py pulsemix 0.9.24    versiune nouă (o schimbă și în README)
"""
import pathlib, re, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

AICI = pathlib.Path(__file__).resolve().parent
README = AICI.parent.parent / "README.md"
# id: tehnologie, contur (2 culori), umplere (2 culori)
APPS = {
    "pulsemix": ("Electron 33", "#ff3d5a", "#ff8a3d", "#c81f3f", "#b8431a"),
    "pulserec": ("C++ și .NET 10", "#b45cff", "#ff4fc3", "#7a2be0", "#b8268f"),
    "pulsestudio": ("C++ și Qt 6", "#9b6bff", "#4f8dff", "#5b34c9", "#2459d6"),
    "pulseone": ("Electron și TypeScript", "#5b7bff", "#2fd0ff", "#3550e0", "#0f74b8"),
    "pulsemp": ("C++ și Qt 6", "#d65cff", "#5b8cff", "#8a2fd0", "#3a56d8"),
}
FONT = [TTFont(AICI / f"figtree-{n}.ttf") for n in ("latin", "latin-ext")]
H, MARIME, BAZA = 24, 12, 16.2


def text(t, x):
    """Litere transformate în contur, ca insigna să arate la fel pe orice calculator."""
    d, k = [], MARIME / 1000
    for c in t:
        f = next(f for f in FONT if ord(c) in f.getBestCmap())
        g, s = f.getBestCmap()[ord(c)], f.getGlyphSet()
        p = SVGPathPen(s, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
        s[g].draw(TransformPen(p, (k, 0, 0, -k, x, BAZA)))
        d.append(p.getCommands())
        x += s[g].width * k
    return "".join(d), x


def svg(eticheta, valoare, culori):
    c1, c2, u1, u2 = culori
    a, x = text(eticheta, 8)
    m = round(x + 6)
    if valoare:
        b, x = text(valoare, m + 7)
        W = round(x + 8)
        corp = (f'<rect width="{W}" height="{H}" rx="5.5" fill="#0d0d16"/><path d="M{m} 0H{W - 5.5}a5.500 5.500 0 0 1 5.500 5.500v13a5.500 5.500 0 0 1-5.500 5.500H{m}z" fill="url(#k)"/>'
                f'<path fill="#cfc9e4" d="{a}"/><path fill="#fff" d="{b}"/>')
    else:
        a, x = text(eticheta, 26)
        W = round(x + 9)
        corp = (f'<rect width="{W}" height="{H}" rx="5.5" fill="url(#k)"/><path d="M14.700 7.200v6.300M12 11l2.700 2.700L17.400 11M10 15.200v1.500h9.400v-1.500" fill="none" stroke="#fff" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path fill="#fff" d="{a}"/>')
    grad = lambda i, p, q: f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x2="{W}" y2="0"><stop stop-color="{p}"/><stop offset="1" stop-color="{q}"/></linearGradient>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img"><title>{eticheta} {valoare}</title>'.replace(" </title>", "</title>")
            + f'<defs>{grad("g", c1, c2)}{grad("k", u1, u2)}</defs>{corp}<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="5" fill="none" stroke="url(#g)"/></svg>\n')


def main():
    readme = README.read_text(encoding="utf-8")
    if len(sys.argv) == 3:
        app, v = sys.argv[1:]
        readme, n = re.subn(rf'(versiune-{app}\.svg" alt="Versiune )[^"]+', rf"\g<1>{v}", readme)
        if n != 1 or app not in APPS:
            sys.exit(f"Nu găsesc aplicația {app}. Sunt: {', '.join(APPS)}")
        README.write_text(readme, encoding="utf-8")
    for app, (tehnologie, *culori) in APPS.items():
        versiune = re.search(rf'versiune-{app}\.svg" alt="Versiune ([^"]+)"', readme).group(1)
        for nume, e, v in (("versiune", "Versiune", versiune), ("windows", "Windows", "10 | 11"), ("tehnologie", "Tehnologie", tehnologie), ("status", "Status", "În dezvoltare"), ("descarca", "Descarcă", "")):
            (AICI / f"{nume}-{app}.svg").write_text(svg(e, v, culori), encoding="utf-8")


if __name__ == "__main__":
    main()
