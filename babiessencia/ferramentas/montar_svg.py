# Monta as versões SVG do logo a partir de logo_tracado.json
# Uso: python3 -I montar_svg.py logo_tracado.json pasta_saida
import sys, json, os

info = json.load(open(sys.argv[1]))
out = sys.argv[2]
os.makedirs(out, exist_ok=True)

VINHO, COBRE, FIO = '#561A1E', '#A05C4A', '#BDA9A6'
# área útil do desenho (coordenadas do recorte)
VB = (16, 24, 636, 218)  # x, y, largura, altura
vb = ' '.join(str(v) for v in VB)
px0 = info['palavra_bbox'][0]

def fios(cor, opac=1):
    a, b, c = info['fio_sup_esq'], info['fio_sup_dir'], info['fio_inf']
    o = f' stroke-opacity="{opac}"' if opac != 1 else ''
    return (f'<g stroke="{cor}"{o} stroke-width="1.6" fill="none">'
            f'<line x1="{a["x0"]}" y1="{a["y"]:.1f}" x2="{a["x1"]}" y2="{a["y"]:.1f}"/>'
            f'<line x1="{b["x0"]}" y1="{b["y"]:.1f}" x2="{b["x1"]}" y2="{b["y"]:.1f}"/>'
            f'<line x1="{c["x0"]}" y1="{c["y"]:.1f}" x2="{c["x1"]}" y2="{c["y"]:.1f}" stroke-width="1.3"/></g>')

def svg(corpo, defs='', titulo='babiessencia'):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img" aria-label="{titulo}">'
            f'{defs}{corpo}</svg>\n')

grad = ('<defs><linearGradient id="bg-degrade" gradientUnits="userSpaceOnUse" x1="346" y1="0" x2="400" y2="0">'
        f'<stop offset="0" stop-color="{VINHO}"/><stop offset="1" stop-color="{COBRE}"/></linearGradient></defs>')

def palavra(fill):
    return f'<path fill="{fill}" fill-rule="evenodd" d="{info["palavra"]}"/>'

def ramo(cv, cc):
    return (f'<path fill="{cv}" fill-rule="evenodd" d="{info["ramo_vinho"]}"/>'
            f'<path fill="{cc}" fill-rule="evenodd" d="{info["ramo_cobre"]}"/>')

versoes = {
    'logo-principal.svg': svg(grad + fios(FIO) + ramo(VINHO, COBRE) + palavra('url(#bg-degrade)')),
    'logo-vinho.svg': svg(fios(VINHO, .45) + ramo(VINHO, VINHO) + palavra(VINHO)),
    'logo-creme.svg': svg(fios('#F8EFE2', .55) + ramo('#F8EFE2', '#F8EFE2') + palavra('#F8EFE2')),
    'logo-preto.svg': svg(fios('#000', .4) + ramo('#000', '#000') + palavra('#000')),
}
for nome, conteudo in versoes.items():
    open(os.path.join(out, nome), 'w').write(conteudo)

# símbolo: só o ramo, com margem
rx0, ry0, rx1, ry1 = info['ramo_bbox']
m = 8
simb_vb = f'{rx0 - m} {ry0 - m} {rx1 - rx0 + 2 * m} {ry1 - ry0 + 2 * m}'
for nome, (cv, cc) in {'simbolo-ramo.svg': (VINHO, COBRE), 'simbolo-ramo-creme.svg': ('#F8EFE2', '#F8EFE2'),
                       'simbolo-ramo-vinho.svg': (VINHO, VINHO)}.items():
    open(os.path.join(out, nome), 'w').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{simb_vb}" role="img" aria-label="ramo babiessencia">{ramo(cv, cc)}</svg>\n')

# palavra + ramo, sem os fios (foto de perfil, carimbo)
wx0, wy0, wx1, wy1 = info['palavra_bbox']
m = 6
open(os.path.join(out, 'logo-sem-fios.svg'), 'w').write(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{wx0 - m} {ry0 - m} {wx1 - wx0 + 2 * m} {wy1 - ry0 + 2 * m}" role="img" aria-label="babiessencia">'
    f'{grad}{ramo(VINHO, COBRE)}{palavra("url(#bg-degrade)")}</svg>\n')
open(os.path.join(out, 'logo-sem-fios-creme.svg'), 'w').write(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{wx0 - m} {ry0 - m} {wx1 - wx0 + 2 * m} {wy1 - ry0 + 2 * m}" role="img" aria-label="babiessencia">'
    f'{ramo("#F8EFE2", "#F8EFE2")}{palavra("#F8EFE2")}</svg>\n')

# só a palavra (versão reduzida, sem fios e sem ramo)
bx0, by0, bx1, by1 = info['palavra_bbox']
m = 6
open(os.path.join(out, 'logo-palavra.svg'), 'w').write(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{bx0 - m} {by0 - m} {bx1 - bx0 + 2 * m} {by1 - by0 + 2 * m}" role="img" aria-label="babiessencia">'
    f'{grad}{palavra("url(#bg-degrade)")}</svg>\n')
print(sorted(os.listdir(out)))
