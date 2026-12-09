# Copertina del video 3: la clessidra, ULTIMO GIORNO in Jost oro e sotto la riga in corsivo. Uso: python3 copertina3.py
import sys, os
sys.argv = ['monta.py', '3', '9x16']
import importlib.util
spec = importlib.util.spec_from_file_location('m', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'monta.py'))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
from PIL import Image
f = m.fermo('clessidra', 1.0, os.path.join(m.LAV, 'cop.png'), scuro=0.85, sfoca=0, fy=0.5)
im = Image.open(f).convert('RGBA')
m.righe_centrate(im, [('ULTIMO GIORNO', 'jost', 64, m.ORO, 10, 1.6), ('Il Volo delle Radici,', 'corsivo', 84, m.CREMA, 0, 1.2),
                      ('in regalo fino alle 20', 'corsivo', 84, m.CREMA, 0, 1.2)], m.TOP + 230)
im.convert('RGB').save(m.P('output', 'promo', 'promo_3_copertina.jpg'), quality=92)
print('scritta')
