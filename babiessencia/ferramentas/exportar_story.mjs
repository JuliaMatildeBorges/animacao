// Exporta um story animado (HTML com window.render(t) e window.STORY) para MP4.
//
//   node ferramentas/exportar_story.mjs posts/natal/story-natal.html
//   node ferramentas/exportar_story.mjs posts/natal/story-natal.html --quadros 1,3.5,9   (só fotos desses instantes)
//   ... --fontes /caminho/node_modules/@fontsource   (fontes locais, sem internet)
//
// Requisitos: Node 18+, Playwright (Chromium) e ffmpeg. O vídeo sai ao lado do HTML.
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { writeFileSync } from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const { chromium } = createRequire(import.meta.url)('playwright');
const FPS = 30;
const args = process.argv.slice(2);
const html = path.resolve(args[0]);
const opcao = nome => { const i = args.indexOf(nome); return i >= 0 ? args[i + 1] : null; };
const fontes = opcao('--fontes') && path.resolve(opcao('--fontes'));
const quadros = opcao('--quadros') && opcao('--quadros').split(',').map(Number);

function cssLocal(dir) {
  const face = (fam, pasta, peso) => ['latin', 'latin-ext'].map(sub =>
    `@font-face{font-family:"${fam}";font-weight:${peso};font-style:normal;` +
    `src:url("${pathToFileURL(path.join(dir, pasta, 'files', `${pasta}-${sub}-${peso}-normal.woff2`))}") format("woff2");}`).join('\n');
  return [
    ...[400, 500, 600].map(p => face('Cormorant Garamond', 'cormorant-garamond', p)),
    ...[400, 500, 600].map(p => face('Montserrat', 'montserrat', p)),
    face('Pinyon Script', 'pinyon-script', 400),
  ].join('\n');
}

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
if (fontes) await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
const url = pathToFileURL(html); url.search = '?render=1';
await page.goto(url.href, { waitUntil: 'load' });
if (fontes) await page.addStyleTag({ content: cssLocal(fontes) });
await page.evaluate(async () => {
  await Promise.all([...document.fonts].map(f => f.load().catch(() => {})));
  await document.fonts.ready;
  await Promise.all([...document.images].map(i => i.decode().catch(() => {})));
});
const info = await page.evaluate(() => window.STORY);
const clip = { x: 0, y: 0, width: info.largura, height: info.altura };
const base = html.replace(/\.html$/, '');

if (quadros) {
  for (const t of quadros) {
    await page.evaluate(t => window.render(t), t);
    const arq = `${base}_quadro_${t.toFixed(2)}s.png`;
    writeFileSync(arq, await page.screenshot({ type: 'png', clip }));
    console.log(arq);
  }
} else {
  const destino = `${base}.mp4`;
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-',
    '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p',
    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', '-r', String(FPS), destino],
    { stdio: ['pipe', 'inherit', 'inherit'] });
  const fim = new Promise((ok, erro) => ff.on('close', c => c === 0 ? ok() : erro(new Error('ffmpeg saiu com ' + c))));
  const total = Math.round(info.duracao * FPS);
  for (let f = 0; f < total; f++) {
    await page.evaluate(t => window.render(t), f / FPS);
    const png = await page.screenshot({ type: 'png', clip });
    if (!ff.stdin.write(png)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await fim;
  console.log(`${destino} (${total} quadros, ${FPS} fps)`);
}
await browser.close();
