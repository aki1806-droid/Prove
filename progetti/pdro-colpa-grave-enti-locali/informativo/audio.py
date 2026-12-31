import subprocess,re
A=[0.5,9.56,18.23,28.88,41.2,48.9,65.25,80.63];F=97.4667
f=[f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.02,adelay={int(a*1000)}:all=1[b{i}]' for i,a in enumerate(A)]
f+=[''.join(f'[b{i}]' for i in range(8))+f'amix=inputs=8:normalize=0:duration=longest,loudnorm=I=-16:TP=-2:LRA=11,aresample=48000,apad,atrim=0:{F},asplit=2[v][s]',f'[8:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{F},volume=0.16,afade=t=in:d=0.6,afade=t=out:st={F-2.5}:d=2.5[m0]','[m0][s]sidechaincompress=threshold=0.02:ratio=4:attack=100:release=900[m]','[v][m]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.8:level=disabled[o]']
I=sum((['-i',f'voce/v{i}.mp3'] for i in range(1,9)),[])
subprocess.run(['ffmpeg','-v','error','-y',*I,'-i','/home/user/Prove/progetti/pdro-semaforo-15-accessorio/suoni/musica.mp3','-filter_complex',';'.join(f),'-map','[o]','-c:a','aac','-b:a','224k','/dev/shm/cg/a.m4a'],check=True)
