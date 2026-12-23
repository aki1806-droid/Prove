"""Riaggancia tutti i tempi di monta.py dalla voce di Achille (parole.json) a quella di Luca (parole_luca.json). Si usa una volta sola."""
import json,re,difflib,numpy as np
n=lambda w:re.sub(r'\W','',w.lower())
a=json.load(open('parole.json')); b=json.load(open('parole_luca.json')); X=[0];Y=[0]
for i,j,l in difflib.SequenceMatcher(None,[n(w[0]) for w in a],[n(w[0]) for w in b],False).get_matching_blocks():
    for q in range(l):
        if a[i+q][1]>X[-1] and b[j+q][1]>Y[-1]: X.append(a[i+q][1]);Y.append(b[j+q][1])
X+= [X[-1]+20];Y+=[Y[-1]+20]; g=lambda t:round(float(np.interp(t,X,Y)),2)
s=open('monta.py').read(); assert '30, 66.0' in s
s=s.replace('30, 66.0',f'30, {g(66.0)}')
s=re.sub(r'S = dict\((.*?)\)',lambda m:'S = dict('+re.sub(r'=([\d.]+)',lambda k:'='+str(g(float(k[1]))),m[1])+')',s,1)
h,c=s.split('def scena(t):'); c,z=c.split('def pezzo')
c=re.sub(r'(?<=\bt, )(\d+\.\d+)|(?<=\bt < )(\d+\.\d+)|(?<=\bt > )(\d+\.\d+)|(?<=\(t - )(\d+\.\d+)',lambda m:str(g(float(m[0]))),c)
open('monta.py','w').write(h+'def scena(t):'+c+'def pezzo'+z)
m=open('mixa.py').read().replace('achille.mp3','luca.mp3').replace('Voce di Achille','Voce Luca').replace('16400',str(int(g(16.4)*1000))).replace('39700',str(int(g(39.7)*1000))).replace('La_cena_e_servita_9x16','La_cena_e_servita_Luca_9x16'); open('mixa.py','w').write(m)
