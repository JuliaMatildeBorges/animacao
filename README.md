# Vinheta de encerramento: Chef Mauricio Maximiano Gastronomia

Animação do logo para fechar os vídeos. Tem 7 segundos, roda a 30 fps e foi feita direto dos vetores do arquivo original (`src/logo_original.pdf`), então as letras e o dourado são os do logo.

## Arquivos prontos (`saida/`)

| Arquivo | Formato | Uso |
|---|---|---|
| `vinheta_16x9.mp4` | 1920×1080, fundo verde | YouTube e vídeos na horizontal |
| `vinheta_9x16.mp4` | 1080×1920, fundo verde | Reels, TikTok e Shorts |
| `vinheta_16x9_transparente.mov` | 1920×1080, ProRes 4444 com transparência | Para pôr o logo por cima da última cena do vídeo |
| `vinheta_9x16_transparente.mov` | 1080×1920, ProRes 4444 com transparência | O mesmo, na vertical |

Os `.mov` transparentes abrem no Premiere, no DaVinci Resolve e no Final Cut. Basta colocar numa faixa acima do vídeo. No CapCut, use os `.mp4`.

## O que acontece na animação

| Tempo | Momento |
|---|---|
| 0,3 s | Um fio dourado se abre a partir do centro |
| 0,8 s | **MAURICIO MAXIMIANO** sobe de dentro do fio, letra por letra |
| 1,5 s | **GASTRONOMIA** desce do fio |
| 2,0 s | *chef* aparece como se estivesse sendo escrito à mão, e o fio se recolhe |
| 3,2 s | Um reflexo de luz passa pelo dourado |
| 4,3 s a 6,2 s | O logo fica parado, com uma aproximação lenta da câmera |
| 6,2 s a 7 s | Fade para o preto (na versão transparente, o logo some aos poucos) |

## Como alterar e exportar de novo

- **Pré-visualizar:** abra `vinheta.html` no navegador. A animação toca em loop. Para ver o formato vertical, use `vinheta.html?formato=9x16`.
- **Mudar tempos, cores ou tamanho:** os valores ficam no começo do script em `vinheta.html`, no objeto `T` (linha do tempo), em `DURACAO` e em `FORMATOS`.
- **Exportar:** precisa de Node 18+, Playwright e ffmpeg.

```bash
node render.mjs                # gera os 4 vídeos em saida/
node render.mjs 16x9           # só o 16:9 com fundo verde
node render.mjs 9x16 --alpha   # só o 9:16 transparente
node render.mjs 1x1            # formato quadrado (feed)
```

- **Logo novo:** para trocar o logo por outro PDF, rode:

```bash
pdftocairo -svg -f 1 -l 1 novo_logo.pdf /tmp/logo.svg
python3 tools/extrair_logo.py /tmp/logo.svg src/logo-data.js
```

  O extrator espera a mesma estrutura deste PDF: o *chef* e o GASTRONOMIA em branco e o nome com o degradê dourado.
