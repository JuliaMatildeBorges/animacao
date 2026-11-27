# Babi Essência: manual de marca

Manual de marca da @babiessencia (velas artesanais), montado a partir do perfil do Instagram.

| Arquivo | O que é |
|---|---|
| `manual-de-marca.html` | O manual. Abra no navegador. |
| `manual-de-marca.pdf` | O mesmo manual em PDF, 16 páginas, para enviar à cliente. |
| `logo/*.svg` | Logo em vetor: principal, uma cor (vinho, creme, preto), sem fios, só o nome e só o ramo. |
| `logo/png/*.png` | As mesmas versões em PNG com fundo transparente, para o Canva. |
| `logo/png/foto-de-perfil-1080.png` | Foto de perfil pronta, 1080 × 1080. |
| `img/` | Fotos dos posts usadas no manual, recortadas sem a interface do Instagram. |

## Sobre o logo

O vetor foi redesenhado a partir da foto de perfil (`ferramentas/logo-recorte-do-perfil.png`), porque o arquivo original não estava disponível. Se a Babi tiver o arquivo original, ele substitui estes.

Para refazer o vetor a partir de uma imagem melhor (fundo branco, mesmo enquadramento):

```bash
pip install potracer numpy pillow
python3 ferramentas/vetorizar_logo.py imagem.png /tmp/saida 0.25
python3 ferramentas/montar_svg.py /tmp/saida/logo_tracado.json logo
```

As regiões (fios, ramo, nome) estão marcadas em coordenadas do recorte de 670 × 270 px, no começo de `vetorizar_logo.py`.

## Paleta

| Cor | HEX |
|---|---|
| Vinho Babi | `#561A1E` |
| Cobre Essência | `#A05C4A` |
| Creme Vela | `#F8EFE2` |
| Papel | `#E6D8B7` |
| Kraft | `#A68B6B` |
| Rosé Fio | `#BDA9A6` |

Fontes: Cormorant Garamond (títulos), Pinyon Script (detalhe manuscrito), Montserrat (texto).
