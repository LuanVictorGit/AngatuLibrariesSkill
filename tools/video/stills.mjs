/**
  * Renders a list of instants of a composition as PNGs (one bundle, many stills) and a contact sheet,
 * for looking at the picture between renders. Usage: node tools/stills.mjs 3 16.5 26 ...
 *
 * @author Angatu Sistemas
 */
import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition } from '@remotion/renderer';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { mkdirSync } from 'node:fs';

const ROOT = fileURLToPath(new URL('..', import.meta.url));
const OUT = join(ROOT, 'out', 'stills');
mkdirSync(OUT, { recursive: true });
const serveUrl = await bundle({ entryPoint: join(ROOT, 'src', 'index.ts') });
const comp = await selectComposition({ serveUrl, id: process.env.COMP || 'Main', inputProps: { mute: true } });
for (const s of process.argv.slice(2).map(Number)) {
  const frame = Math.round(s * comp.fps);
  await renderStill({ serveUrl, composition: comp, frame, output: join(OUT, `t${String(s).replace('.', '_')}.png`), inputProps: { mute: true }, scale: 0.5 });
  console.log('still', s);
}
