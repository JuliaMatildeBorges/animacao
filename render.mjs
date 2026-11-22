// Exporta a vinheta para vídeo, quadro a quadro.
//
//   node render.mjs                      -> todos os formatos
//   node render.mjs 16x9                 -> só um formato
//   node render.mjs 16x9 --alpha         -> versão com fundo transparente (ProRes 4444)
//   node render.mjs --frames 0,1.5,3     -> só tira fotos desses instantes (conferência)
//   --dir pasta                          -> onde salvar (padrão: saida/)
//
// Requisitos: Node 18+, Playwright (Chromium) e ffmpeg.
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

// require() respeita NODE_PATH (Playwright instalado globalmente) e também node_modules local
const { chromium } = createRequire(import.meta.url)('playwright');

const raiz = path.dirname(fileURLToPath(import.meta.url));
const FPS = 30;
const args = process.argv.slice(2);
const alphaSo = args.includes('--alpha');
const iFrames = args.indexOf('--frames');
const instantes = iFrames >= 0 ? args[iFrames + 1].split(',').map(Number) : null;
const formatos = args.filter(a => /^\d+x\d+$/.test(a));

const iDir = args.indexOf('--dir');
const saida = iDir >= 0 ? path.resolve(args[iDir + 1]) : path.join(raiz, 'saida');
mkdirSync(saida, { recursive: true });

const trabalhos = [];
for (const formato of formatos.length ? formatos : ['16x9', '9x16']) {
  if (!alphaSo) trabalhos.push({ formato, alpha: false });
  if (alphaSo || !formatos.length) trabalhos.push({ formato, alpha: true });
}

const browser = await chromium.launch();
for (const { formato, alpha } of trabalhos) {
  const page = await browser.newPage();
  const url = pathToFileURL(path.join(raiz, 'vinheta.html'));
  url.search = `?render=1&formato=${formato}${alpha ? '&alpha=1' : ''}`;
  await page.goto(url.href);
  const info = await page.evaluate(() => window.VINHETA);
  await page.setViewportSize({ width: info.largura, height: info.altura });
  const shot = () => page.screenshot({ type: 'png', omitBackground: alpha, clip: { x: 0, y: 0, width: info.largura, height: info.altura } });

  if (instantes) {
    for (const t of instantes) {
      await page.evaluate(t => window.render(t), t);
      const arq = path.join(saida, `quadro_${formato}${alpha ? '_alpha' : ''}_${t.toFixed(2)}s.png`);
      writeFileSync(arq, await shot());
      console.log('ok ', arq);
    }
    await page.close();
    continue;
  }

  const nome = `vinheta_${formato}${alpha ? '_transparente.mov' : '.mp4'}`;
  const destino = path.join(saida, nome);
  const codec = alpha
    ? ['-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-vendor', 'apl0']
    : ['-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-pix_fmt', 'yuv420p',
       '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart'];
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-',
    ...(alpha ? [] : ['-vf', 'scale=out_color_matrix=bt709:out_range=tv']), ...codec, '-r', String(FPS), destino], { stdio: ['pipe', 'inherit', 'inherit'] });
  const fim = new Promise((ok, erro) => ff.on('close', c => c === 0 ? ok() : erro(new Error('ffmpeg saiu com ' + c))));

  const total = Math.round(info.duracao * FPS);
  for (let f = 0; f < total; f++) {
    await page.evaluate(t => window.render(t), f / FPS);
    const png = await shot();
    if (!ff.stdin.write(png)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await fim;
  console.log(`ok  ${nome}  (${total} quadros, ${FPS} fps)`);
  await page.close();
}
await browser.close();
