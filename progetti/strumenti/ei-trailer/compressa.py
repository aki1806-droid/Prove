"""Copie a peso fisso: python3 compressa.py <ingresso.mp4> <uscita.mp4> <MB>
Passata singola con tetto di bitrate (il doppio passaggio di libx264 qui si rompe sul file MB-tree).
Audio AAC 160k copiato dal master ricodificato; video al bitrate che sta nel peso con un margine del 6%."""
import sys, subprocess, json

src, dst, mb = sys.argv[1], sys.argv[2], float(sys.argv[3])
d = float(json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'json', src],
                                    capture_output=True, text=True).stdout)['format']['duration'])
totale = mb * 8 * 1024 * 1024 / d * 0.94          # bit/s
v = int(totale - 160_000)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-c:v', 'libx264', '-preset', 'slow', '-b:v', str(v),
                '-maxrate', str(int(v * 1.5)), '-bufsize', str(v * 2), '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                '-map_metadata', '0', '-movflags', '+faststart', dst], check=True)
import os
print(dst, round(os.path.getsize(dst) / 1024 / 1024, 1), 'MB', round(v / 1000), 'kbit/s')
