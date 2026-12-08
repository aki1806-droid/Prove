import glob, sys
from PIL import Image
n = sys.argv[1]; d = glob.glob(f'/home/user/Prove/progetti/pdro-leggende-{n}-*')[0]
ims = [Image.open(f'{d}/grafiche/S0{k}.jpg').resize((270, 476)) for k in range(1, 6)]
f = Image.new('RGB', (1350, 476)); [f.paste(im, (270 * i, 0)) for i, im in enumerate(ims)]
f.save(f'/tmp/claude-0/s/782035574644/scratchpad/f{n}.jpg')
