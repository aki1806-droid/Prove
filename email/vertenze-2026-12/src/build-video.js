// Monta un video verticale: voce battuta per battuta + grafica animata resa fotogramma per fotogramma.
// node build-video.js <A|B> <cartella-audio> <uscita.mp4> <file1.wav,file2.wav,...>
const { chromium } = require('playwright'); const { execFileSync } = require('child_process'); const fs = require('fs'); const path = require('path');
const [which, adir, out, list] = process.argv.slice(2); const FPS = 25, GAP = 0.42, LEAD = 0.35, TAIL = 1.6;
const files = list.split(',').map(f => path.join(adir, f));
const dur = f => +execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).toString();
let t = LEAD; const starts = [], at = [];
files.forEach((f, i) => { starts.push(i ? t - GAP / 2 : 0); at.push(t); t += dur(f) + GAP; });
const total = t - GAP + TAIL;
(async () => {
  const tmp = fs.mkdtempSync('/tmp/vf-'); const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2 });
  await p.goto('file://' + path.resolve(__dirname, 'video.html')); await p.evaluate(() => document.fonts.ready);
  await p.evaluate(([w, s, T]) => build(w, s, T), [which, starts, total]);
  const n = Math.ceil(total * FPS);
  for (let i = 0; i < n; i++) { await p.evaluate(x => seek(x), i / FPS); await p.screenshot({ path: `${tmp}/f${String(i).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 93 }); }
  await b.close();
  const args = ['-v', 'error', '-y', '-framerate', String(FPS), '-i', `${tmp}/f%05d.jpg`];
  files.forEach(f => args.push('-i', f));
  const fc = files.map((f, i) => `[${i + 1}:a]adelay=${Math.round(at[i] * 1000)}:all=1[a${i}]`).join(';') + ';' + files.map((f, i) => `[a${i}]`).join('') + `amix=inputs=${files.length}:normalize=0,apad=whole_dur=${total.toFixed(3)},loudnorm=I=-16:TP=-1.5:LRA=11[a]`;
  args.push('-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart', '-t', total.toFixed(3), out);
  execFileSync('ffmpeg', args); fs.rmSync(tmp, { recursive: true }); console.log(which, 'durata', total.toFixed(1), 's', 'scene', starts.map(x => x.toFixed(2)).join(' '));
})();
