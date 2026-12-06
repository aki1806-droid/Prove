// node rendi.js spec.json  ->  per ogni voce {key, n, dur, z, alpha}: montaggio/g_<key>.mov (ProRes 4444 con alfa) o .mp4
const {chromium} = require('playwright'); const path = require('path'); const fs = require('fs'); const {spawn} = require('child_process');
const D = path.resolve(__dirname, '..'); const FPS = 30;
const spec = JSON.parse(fs.readFileSync(process.argv[2]));
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({viewport: {width: 1080, height: 1920}});
  await p.goto('file://' + D + '/grafica/scene.html'); await p.evaluate(() => document.fonts.ready);
  for (const s of spec) {
    const out = `${D}/montaggio/g_${s.key}.${s.alpha ? 'mov' : 'mp4'}`;
    if (fs.existsSync(out) && !process.env.RIFAI) { console.log('già fatto', out); continue; }
    const enc = s.alpha ? ['-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le']
                        : ['-c:v', 'libx264', '-crf', '15', '-preset', 'medium', '-pix_fmt', 'yuv420p'];
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-', ...enc, out]);
    const N = Math.round(s.dur * FPS);
    for (let i = 0; i < N; i++) {
      await p.evaluate(([n, t, T, z]) => disegna(n, t, T, z), [s.n, i / FPS, s.dur, s.z || []]);
      const buf = await p.screenshot({omitBackground: !!s.alpha, type: 'png'});
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r)); console.log(out, N);
  }
  await b.close();
})();
