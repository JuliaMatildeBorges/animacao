"""Extrai os vetores do logo (PDF -> SVG via pdftocairo) e separa em letras.

Uso:
  pdftocairo -svg -f 1 -l 1 src/logo_original.pdf /tmp/logo.svg
  python3 tools/extrair_logo.py /tmp/logo.svg src/logo-data.js
"""
import json
import re
import sys

src, out = sys.argv[1], sys.argv[2]
svg = open(src, encoding="utf-8").read()
page1 = svg.split("<page>")[1].split("</page>")[0]
defs = svg.split("<defs>")[1].split("</defs>")[0]


def subpaths(d):
    """Divide um atributo d (M/L/C/Z absolutos do cairo) em subcaminhos."""
    toks = re.findall(r"[MLCZ]|-?[\d.]+", d)
    paths, cur, pts = [], [], []
    i = 0
    while i < len(toks):
        t = toks[i]
        if t == "M":
            if cur:
                paths.append((" ".join(cur), pts))
            x, y = float(toks[i + 1]), float(toks[i + 2])
            cur, pts = [f"M{x:.3f} {y:.3f}"], [(x, y)]
            i += 3
        elif t == "L":
            x, y = float(toks[i + 1]), float(toks[i + 2])
            cur.append(f"L{x:.3f} {y:.3f}")
            pts.append((x, y))
            i += 3
        elif t == "C":
            v = [float(v) for v in toks[i + 1:i + 7]]
            cur.append("C" + " ".join(f"{a:.3f}" for a in v))
            pts += [(v[0], v[1]), (v[2], v[3]), (v[4], v[5])]
            i += 7
        elif t == "Z":
            cur.append("Z")
            i += 1
        else:
            raise ValueError(t)
    if cur:
        paths.append((" ".join(cur), pts))
    # descarta subcaminhos degenerados (um M solto depois de Z)
    return [(d, p) for d, p in paths if len(p) > 1]


def bbox(pts):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return [min(xs), min(ys), max(xs), max(ys)]


def inside(a, b, tol=0.01):
    return a[0] >= b[0] - tol and a[1] >= b[1] - tol and a[2] <= b[2] + tol and a[3] <= b[3] + tol


def glyphs(d):
    """Agrupa subcaminhos: um furo (contido no bbox de outro) pertence à letra externa."""
    sp = [(dd, bbox(p)) for dd, p in subpaths(d)]
    # maiores primeiro, para que o contorno externo exista antes do furo
    sp.sort(key=lambda x: -(x[1][2] - x[1][0]) * (x[1][3] - x[1][1]))
    groups = []
    for dd, bb in sp:
        for g in groups:
            if inside(bb, g["bbox"]):
                g["d"] += " " + dd
                break
        else:
            groups.append({"d": dd, "bbox": bb})
    groups.sort(key=lambda g: g["bbox"][0])
    for g in groups:
        g["bbox"] = [round(v, 3) for v in g["bbox"]]
    return groups


white = re.findall(r'<path fill-rule="nonzero" fill="rgb\(100%, 100%, 100%\)" fill-opacity="1" d="([^"]+)"', page1)
chef_d, gastro_d = white[0], white[1]
clip2 = re.search(r'<clipPath id="clip-2">\s*<path clip-rule="nonzero" d="([^"]+)"', defs).group(1)

grad = re.search(r'<linearGradient id="linear-pattern-0" gradientUnits="userSpaceOnUse" '
                 r'x1="([\d.]+)" y1="([\d.]+)" x2="([\d.]+)" y2="([\d.]+)" '
                 r'gradientTransform="matrix\(([\d., -]+)\)">(.*?)</linearGradient>', defs, re.S)
x1, y1, x2, y2 = (float(v) for v in grad.group(1, 2, 3, 4))
a, b, c, dd, e, f = (float(v) for v in grad.group(5).split(","))
p1 = (a * x1 + c * y1 + e, b * x1 + dd * y1 + f)
p2 = (a * x2 + c * y2 + e, b * x2 + dd * y2 + f)
stops = re.findall(r'offset="([\d.]+)" stop-color="rgb\(([\d.]+)%, ([\d.]+)%, ([\d.]+)%\)"', grad.group(6))
stops = [(float(o), "#%02x%02x%02x" % tuple(round(float(v) * 2.55) for v in (r, g, bl))) for o, r, g, bl in stops]
# 241 paradas -> ~13 (a cada 20) é visualmente idêntico
slim = stops[::20]
if slim[-1] != stops[-1]:
    slim.append(stops[-1])

bg = re.search(r'fill="rgb\(([\d.]+)%, ([\d.]+)%, ([\d.]+)%\)"', page1).groups()

data = {
    "background": "#%02x%02x%02x" % tuple(round(float(v) * 2.55) for v in bg),
    "chef": glyphs(chef_d),
    "nome": glyphs(clip2),
    "gastronomia": glyphs(gastro_d),
    "gradiente": {"x1": round(p1[0], 3), "y1": round(p1[1], 3), "x2": round(p2[0], 3), "y2": round(p2[1], 3),
                  "stops": slim},
}
with open(out, "w", encoding="utf-8") as fh:
    if out.endswith(".js"):
        fh.write("// Gerado por tools/extrair_logo.py a partir de src/logo_original.pdf\n")
        fh.write("window.LOGO = " + json.dumps(data, ensure_ascii=False) + ";\n")
    else:
        json.dump(data, fh, ensure_ascii=False, indent=1)
for k in ("chef", "nome", "gastronomia"):
    print(k, len(data[k]), [g["bbox"] for g in data[k]])
print(data["background"], data["gradiente"]["x1"], data["gradiente"]["y1"], data["gradiente"]["x2"], data["gradiente"]["y2"])
