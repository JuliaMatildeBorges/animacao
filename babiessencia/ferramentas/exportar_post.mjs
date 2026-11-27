// Exporta um post HTML para PNG no tamanho exato do elemento #post.
//
//   node ferramentas/exportar_post.mjs posts/natal/post-natal.html
//   node ferramentas/exportar_post.mjs posts/natal/post-natal.html --fontes /caminho/node_modules/@fontsource
//
// Sem --fontes, as fontes vêm do Google Fonts (precisa de internet).
// Com --fontes, usa os arquivos do @fontsource (cormorant-garamond, montserrat, pinyon-script).
// O PNG sai ao lado do HTML, com o mesmo nome.
import { createRequire } from 'node:module';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const { chromium } = createRequire(import.meta.url)('playwright');
const args = process.argv.slice(2);
const html = path.resolve(args[0]);
const iF = args.indexOf('--fontes');
const fontes = iF >= 0 ? path.resolve(args[iF + 1]) : null;

function cssLocal(dir) {
  const face = (fam, pasta, peso, estilo = 'normal') => ['latin', 'latin-ext'].map(sub =>
    `@font-face{font-family:"${fam}";font-weight:${peso};font-style:${estilo};` +
    `src:url("${pathToFileURL(path.join(dir, pasta, 'files', `${pasta}-${sub}-${peso}-${estilo}.woff2`))}") format("woff2");}`).join('\n');
  return [
    ...[400, 500, 600].flatMap(p => [face('Cormorant Garamond', 'cormorant-garamond', p), face('Cormorant Garamond', 'cormorant-garamond', p, 'italic')]),
    ...[400, 500, 600].map(p => face('Montserrat', 'montserrat', p)),
    face('Pinyon Script', 'pinyon-script', 400),
  ].join('\n');
}

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1200, height: 1500 }, deviceScaleFactor: 1 });
if (fontes) await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
await page.goto(pathToFileURL(html).href, { waitUntil: 'load' });
if (fontes) await page.addStyleTag({ content: cssLocal(fontes) });
await page.evaluate(async () => {
  await Promise.all([...document.fonts].map(f => f.load().catch(() => {})));
  await document.fonts.ready;
});
await page.waitForTimeout(300);
const saida = html.replace(/\.html$/, '.png');
await page.locator('#post').screenshot({ path: saida });
console.log(saida);
await browser.close();
