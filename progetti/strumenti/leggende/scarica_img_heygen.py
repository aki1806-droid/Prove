"""Scarica le illustrazioni fatte con HeyGen create_image (puntate 16-24).
    python3 scarica_img_heygen.py "NN K url" ...   -> pdro-leggende-NN-*/img/S0K.png e grafiche/S0K.jpg
Gli url restano anche in pdro-leggende-di-corsia/img_heygen.json (servono per image_to_video)."""
import glob, json, os, subprocess, sys
from PIL import Image
QUI = os.path.dirname(os.path.abspath(__file__)); PR = os.path.dirname(os.path.dirname(QUI))
J = f'{PR}/pdro-leggende-di-corsia/img_heygen.json'
R = json.load(open(J)) if os.path.exists(J) else {}
for a in sys.argv[1:]:
    n, k, u = a.split(' ', 2); d = glob.glob(f'{PR}/pdro-leggende-{n}-*')[0]
    png = f'{d}/img/S0{k}.png'
    subprocess.run(['curl', '-sfL', '-o', png, u], check=True)
    Image.open(png).convert('RGB').save(f'{d}/grafiche/S0{k}.jpg', quality=92)
    R[f'{n}/S0{k}'] = u
json.dump(R, open(J, 'w'), indent=1)
print('scaricate', len(sys.argv) - 1, 'in tutto', len(R))
