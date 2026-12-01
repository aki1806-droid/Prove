// Renderizza una scena delle «Leggende di corsia» da motore.html, 25 fps.
//   node rendi.mjs <progetto> <scena.json> <durata> <uscita.mov|.mp4|cartella> [prova t1,t2]
// scena.json: {"tipo":..., "inizio": secondi globali, "el":[...]}; le parole (audio/parole.json, tempi globali) vengono
// spostate di -inizio, così le ancore valgono nel tempo della scena.
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const QUI = path.dirname(fileURLToPath(import.meta.url));
const [prog, sfile, durata, usc, prova] = process.argv.slice(2);
const base = path.resolve(prog);
const scena = JSON.parse(fs.readFileSync(path.resolve(sfile), 'utf8'));
const ep = JSON.parse(fs.readFileSync(path.join(base, 'grafica/ep.json'), 'utf8'));
const i0 = scena.inizio || 0;
const parole = JSON.parse(fs.readFileSync(path.join(base, 'audio/parole.json'), 'utf8')).map(p => ({ w: p.w, a: p.a - i0, b: p.b - i0 }));
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--allow-file-access-from-files'] });
const pg = await b.newPage({ viewport: { width: 1080, height: 1920 } });
pg.on('pageerror', e => { console.error('ERRORE', e.message); process.exit(1); });
await pg.goto('file://' + path.join(QUI, 'motore.html'));
await pg.evaluate(d => window.prepara(d), { base: 'file://' + base, scena, parole, ep, i0 });
const fot = async t => Buffer.from(await pg.evaluate(t => { window.disegna(t); return document.getElementById('c').toDataURL('image/png').slice(22); }, t), 'base64');
if (prova) {
  fs.mkdirSync(usc, { recursive: true });
  for (const t of prova.split(',').map(Number)) fs.writeFileSync(path.join(usc, `${path.basename(sfile, '.json')}_${t}.png`), await fot(t));
} else {
  const n = Math.round(Number(durata) * 25), alfa = usc.endsWith('.mov');
  const cod = alfa ? ['-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-qscale:v', '9']
                   : ['-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p'];
  const ff = spawn('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', '25', '-c:v', 'png', '-i', '-', ...cod, usc], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let f = 0; f < n; f++) { const buf = await fot(f / 25); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
  console.log(sfile, n, 'fotogrammi');
}
await b.close();
