"""python3 provino.py uscita.jpg [larghezza] file...: provino affiancato di immagini (o 5 fotogrammi per clip)."""
import sys,subprocess,io
from PIL import Image,ImageDraw
o,w=sys.argv[1],int(sys.argv[2]);R=[]
for f in sys.argv[3:]:
    if f.endswith('.mp4'):
        r=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',f'fps=1,scale={w}:-2,tile=5x1','-frames:v','1','-f','image2pipe','-c:v','mjpeg','-'],capture_output=True).stdout; im=Image.open(io.BytesIO(r))
    else: im=Image.open(f).convert('RGB'); im=im.resize((w,im.height*w//im.width))
    ImageDraw.Draw(im).text((5,5),f.split('/')[-1],fill=(255,255,0)); R.append(im)
n=2 if R[0].width>w*2 else 5; W,H=R[0].size; s=Image.new('RGB',(n*W,-(-len(R)//n)*H))
for i,im in enumerate(R): s.paste(im,(i%n*W,i//n*H))
s.save(o,quality=88)
