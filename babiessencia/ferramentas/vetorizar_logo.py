# Vetoriza o logo babiessencia a partir do recorte do print.
# Uso: python3 -I vetorizar_logo.py recorte.png saida_dir
import sys, json
import numpy as np
from PIL import Image
import potrace

src, out = sys.argv[1], sys.argv[2]
LIMIAR = float(sys.argv[3]) if len(sys.argv) > 3 else 0.25
ESC = 4  # fator de ampliação antes de vetorizar

VINHO = np.array([86, 26, 30], float)
COBRE = np.array([160, 92, 74], float)

im = np.asarray(Image.open(src).convert('RGB'), float)
H, W, _ = im.shape

def alfa_resid(cor):
    # pixel = a*cor + (1-a)*branco  ->  a por canal
    a = (255 - im) / np.maximum(255 - cor, 1)
    am = np.clip(a.mean(axis=2), 0, 1)
    rec = am[..., None] * cor + (1 - am[..., None]) * 255
    return am, np.abs(rec - im).sum(axis=2)

a_v, r_v = alfa_resid(VINHO)
a_c, r_c = alfa_resid(COBRE)
eh_vinho = r_v <= r_c
alfa = np.where(eh_vinho, a_v, a_c)

ys, xs = np.mgrid[0:H, 0:W]

# Regiões (coordenadas do recorte de 670x270)
fio_sup = (ys >= 98) & (ys <= 114) & ((xs < 250) | (xs > 394))
fio_inf = (ys >= 222)
ramo = (ys < 138) & (xs >= 245) & (xs <= 410) & ~fio_sup
palavra = (ys >= 124) & (ys < 222) & ~ramo

def medir_fio(reg):
    m = (alfa > 0.15) & reg
    yy, xx = np.nonzero(m)
    return dict(x0=int(xx.min()), x1=int(xx.max()), y=float((yy * alfa[yy, xx]).sum() / alfa[yy, xx].sum()),
                esp=float(alfa[m].sum() / (xx.max() - xx.min() + 1)))

def ampliar(campo):
    img = Image.fromarray((campo * 255).astype(np.uint8))
    img = img.resize((W * ESC, H * ESC), Image.LANCZOS)
    return np.asarray(img, float) / 255

def tracar(mascara_alfa):
    bm = potrace.Bitmap(~(ampliar(mascara_alfa) > LIMIAR))  # potracer preenche os valores "escuros"
    plist = bm.trace(turdsize=6, alphamax=1.0, opticurve=True, opttolerance=0.2)
    d = []
    f = lambda p: f'{p.x / ESC:.2f} {p.y / ESC:.2f}'
    for curve in plist:
        d.append('M' + f(curve.start_point))
        for s in curve.segments:
            if s.is_corner:
                d.append('L' + f(s.c) + 'L' + f(s.end_point))
            else:
                d.append('C' + f(s.c1) + ' ' + f(s.c2) + ' ' + f(s.end_point))
        d.append('Z')
    return ''.join(d)

info = {
    'w': W, 'h': H,
    'fio_sup_esq': medir_fio(fio_sup & (xs < 250)),
    'fio_sup_dir': medir_fio(fio_sup & (xs > 394)),
    'fio_inf': medir_fio(fio_inf),
    'palavra': tracar(np.where(palavra, alfa, 0)),
    'ramo_vinho': tracar(np.where(ramo & eh_vinho, alfa, 0)),
    'ramo_cobre': tracar(np.where(ramo & ~eh_vinho, alfa, 0)),
}
# limites do desenho da palavra, para posicionar o degradê
pm = (alfa > 0.5) & palavra
yy, xx = np.nonzero(pm)
info['palavra_bbox'] = [int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max())]
rm = (alfa > 0.5) & ramo
yy, xx = np.nonzero(rm)
info['ramo_bbox'] = [int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max())]
json.dump(info, open(f'{out}/logo_tracado.json', 'w'))
print({k: (v if not isinstance(v, str) else len(v)) for k, v in info.items()})
