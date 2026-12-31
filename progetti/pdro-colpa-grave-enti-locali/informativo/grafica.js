const V='#00633A',K='#0C2A1D',M='#E6F1EB',N='#A9DBC1',RO='#C80A2C',RT='#FBE9EC',GR='#5B6B63',L='#CFDCD5',OR='#F2B632',BI='#fff';
const cl=x=>Math.min(Math.max(x,0),1),ez=x=>1-Math.pow(1-cl(x),3),lis=x=>{x=cl(x);return x*x*(3-2*x)},mo=x=>x<=0?0:1-Math.exp(-6*x)*Math.cos(9*x);
const an=(u,a,d=.5)=>ez((u-a)/d),mi=n=>Math.round(n).toString().replace(/\B(?=(\d{3})+$)/g,'.');
const r=(x,y,w,h,f,q=14,e='')=>`<rect x=${x} y=${y} width=${Math.max(0,w)} height=${Math.max(0,h)} rx=${q} fill="${f}" ${e} />`;
const t_=(x,y,s,z,f=K,w=700,a='start',e='')=>`<text x=${x} y=${y} font-size=${z} fill="${f}" font-weight=${w} text-anchor=${a} ${e}>${s}</text>`;
const g_=(s,x=0,y=0,k=1,o=1,ro=0)=>`<g transform="translate(${x} ${y}) rotate(${ro}) scale(${k})" opacity=${o}>${s}</g>`;
const su=(u,a,s,d=.5)=>{const q=an(u,a,d);return q<=0?'':g_(s,0,(1-q)*36,1,q)};
const p_=(d,f='none',st='none',w=0,e='')=>`<path d="${d}" fill="${f}" stroke="${st}" stroke-width=${w} stroke-linecap=round stroke-linejoin=round ${e} />`;
const c_=(x,y,q,f,st='none',w=0)=>`<circle cx=${x} cy=${y} r=${Math.max(0,q)} fill="${f}" stroke="${st}" stroke-width=${w} />`;
const spunta=(x,y,k,c=BI,w=10)=>p_(`M${x-22*k} ${y+1*k} l${15*k} ${16*k} l${29*k} ${-33*k}`,'none',c,w*k);
const arco=(cx,cy,R,a,b)=>{const f=v=>[cx+R*Math.cos(v),cy+R*Math.sin(v)],[x,y]=f(a),[X,Y]=f(b);return `M${x} ${y} A${R} ${R} 0 ${b-a>Math.PI?1:0} 1 ${X} ${Y}`};
// ---- oggetti
function tachimetro(q){const a=Math.PI*(1+q);return p_(arco(0,0,92,Math.PI,Math.PI*1.5),'none',V,30,'style="stroke-linecap:butt"')+p_(arco(0,0,92,Math.PI*1.5,Math.PI*1.78),'none',OR,30,'style="stroke-linecap:butt"')+p_(arco(0,0,92,Math.PI*1.78,Math.PI*2),'none',RO,30,'style="stroke-linecap:butt"')+p_(`M0 0 L${74*Math.cos(a)} ${74*Math.sin(a)}`,'none',K,12)+c_(0,0,15,K)}
function calendario(a,b,q,W=200,H=190){ // foglio che gira da a a b
 const z=H*.26,cy=z+(H-z)/2,h=(H-z)/2,te=(s,o=1)=>t_(W/2,cy+W*.115,s,W*.33,K,800,'middle');const id='k'+W+Math.round(H);
 const met=(s,su_)=>`<g clip-path="url(#${id}${su_?'a':'b'})">${r(0,z-14,W,H-z+14,BI,W*.07,`stroke="${L}" stroke-width=${W*.015}`)}${te(s)}</g>`;
 let o=`<defs><clipPath id=${id}a><rect x=-9 y=${z-20} width=${W+18} height=${h+20} /></clipPath><clipPath id=${id}b><rect x=-9 y=${cy} width=${W+18} height=${h+12} /></clipPath></defs>`;
 o+=r(6,12,W,H,'#0C2A1D22',W*.07);o+=met(q>0?b:a,1)+met(q>=1?b:a,0);
 if(q>0&&q<1){const c=Math.cos(Math.PI*q);o+=c>0?`<g transform="translate(0 ${cy}) scale(1 ${c}) translate(0 ${-cy})">${met(a,1)}</g>`:`<g transform="translate(0 ${cy}) scale(1 ${-c}) translate(0 ${-cy})">${met(b,0)}</g>`}
 o+=p_(`M0 ${cy} H${W}`,'none',L,W*.012);o+=`<path d="M0 ${z} V${W*.07} Q0 0 ${W*.07} 0 H${W-W*.07} Q${W} 0 ${W} ${W*.07} V${z} Z" fill="${RO}" />`;for(const x of [.1,.9])o+=r(W*x-W*.03,-W*.07,W*.06,W*.17,K,W*.03);return o}
function ombrello(q,R=110){const w=.12+.88*q,x=v=>v*w;let o=p_(`M0 ${-R*1.02} V${R*.82} q0 ${R*.24} ${R*.24} ${R*.24} q${R*.2} 0 ${R*.2} ${-R*.2}`,'none',K,R*.075);
 const arc=(a,b,f)=>`<path d="M${x(a)} 0 Q${x(a*.86)} ${-R*.98} 0 ${-R*.98} Q${x(b*.86)} ${-R*.98} ${x(b)} 0 Q${x((a+b)/2)} ${-R*.2} ${x(a)} 0Z" fill="${f}" />`;
 return o+arc(-R,-R*.34,V)+arc(-R*.34,R*.34,BI)+p_(`M${x(-R*.34)} 0 Q${x(-R*.29)} ${-R*.98} 0 ${-R*.98} Q${x(R*.29)} ${-R*.98} ${x(R*.34)} 0 Q0 ${-R*.2} ${x(-R*.34)} 0Z`,'none',L,2)+arc(R*.34,R,RO)}
const G=[
// 0 apertura: tre strumenti che anticipano i tre temi
u=>{let o='';const T=[['Quanto rischi',2.6],['Che cosa cambia|sulla polizza',3.85],['Che cosa copre|la polizza CISL FP',5.6]];
 T.forEach(([s,a],i)=>{const y=i*276,q=an(u,-.35+i*.15,.55),ac=.28+.72*an(u,a-.15,.4);if(q<=0)return;const l=s.split('|');let z=r(0,y,936,250,M,20);
 z+=i==0?g_(tachimetro(.15+.66*lis((u-a-.1)/1.1)+.02*Math.sin(u*5)),180,y+168,1.05):i==1?g_(calendario('2027','2028',lis((u-a-.5)/.7),190,168),86,y+44):g_(ombrello(mo((u-a-.1)*1.1),96),180,y+130);
 z+=l.map((w,j)=>t_(370,y+(l.length==1?144:112+j*66),w,58,K,800)).join('');o+=g_(z,(1-q)*120,0,1,q*ac)});return o},
// 1 definizione: la regola spezzata, i fatti deformati dalla lente
u=>{let o='';const a=an(u,.1),b=an(u,.25),a1=.28+.72*an(u,1.5),b1=.28+.72*an(u,3.7),k=lis((u-2.3)/.45);
 let f=r(0,0,452,560,M,20);const pag=(d,x,ro)=>`<g transform="translate(${x} 0) rotate(${ro} 226 200)"><path d="${d}" fill=#fff stroke="${L}" stroke-width=4 /></g>`;
 const zz='L252 60 L214 128 L246 196 L206 262 L236 340';f+=g_(`<path d="M106 60 ${zz} L106 340Z" fill=#fff stroke="${L}" stroke-width=4 />`+[110,150,250,290].map(y=>r(134,y,y==150?60:72,12,L,6)).join(''),-k*16,0,1,1,-k*4)+g_(`<path d="M346 60 ${zz} L346 340Z" fill=#fff stroke="${L}" stroke-width=4 />`+[110,150,250,290].map(y=>r(262,y,56,12,L,6)).join(''),k*24,-k*14,1,1,k*5);
 f+=k<=.02?p_('M252 62 L214 128 L246 196 L206 262 L236 338','none','#fff',5):p_('M252 50 L214 128 L246 196 L206 262 L236 352','none',RO,9*k,`stroke-dasharray=340 stroke-dashoffset=${340*(1-k)}`);
 f+=g_(c_(0,0,52,V)+t_(0,24,'§',74,BI,800,'middle'),120,330)+t_(226,448,'Violazione manifesta',42,K,800,'middle')+t_(226,498,'delle norme',42,K,800,'middle');if(a>0)o+=g_(f,0,(1-a)*40,1,a*a1);
 let h=r(0,0,452,560,M,20)+r(96,56,260,300,BI,10,`stroke="${L}" stroke-width=4`)+[0,1,2,3,4].map(i=>r(126,96+i*48,[200,160,200,130,180][i],16,L,8)).join('');const x=226+64*Math.sin((u-3.7)*1.1),y=200+52*Math.cos((u-3.7)*.9);
 h+=`<defs><clipPath id=len><circle cx=${x} cy=${y} r=84 /></clipPath></defs>`+p_(`M${x+62} ${y+62} l74 74`,'none',K,26)+c_(x,y,90,BI,K,14)+`<g clip-path="url(#len)">`+[0,1,2,3,4].map(i=>{const yy=y+(96+i*48-y+8)*1.7,ww=[200,160,200,130,180][i];let d='';for(let j=0;j<=16;j++){const X=x+(126+ww*j/16-x)*1.7;d+=(j?'L':'M')+X+' '+(yy+13*Math.sin(j*1.1+u*3+i))}return p_(d,'none',RO,24)}).join('')+'</g>';
 h+=t_(226,448,'Travisamento',42,K,800,'middle')+t_(226,498,'dei fatti',42,K,800,'middle');if(b>0)o+=g_(h,484,(1-b)*40,1,b*b1);
 return o+su(u,5.85,r(0,600,936,150,V,20)+t_(468,694,'Non basta un errore qualsiasi',56,BI,800,'middle'))},
// 2 limite: trenta quadretti su cento, due annualita
u=>{let o='',n=0;const a=an(u,.1,.6),z=30*lis((u-2.5)/1.2);for(let i=0;i<100;i++){const x=(i%10)*43,y=(i/10|0)*43,on=i<z;o+=r(x+3,y+3,37,37,on?V:L,7,`opacity=${a}`)}
 o+=su(u,2.5,t_(0,540,mi(30*lis((u-2.5)/1.2))+'%',130,V,800)+t_(4,592,'del danno accertato',40,K,700));
 const m=(k,x)=>{let s='';for(let i=0;i<12;i++){const q=an(u,4.7+k*.45+i*.035,.25);if(q>0){const y=392-i*28-(1-q)*120;s+=`<g opacity=${q}><path d="M${x} ${y} v22 a88 22 0 0 0 176 0 v-22Z" fill=#D49A1B /><ellipse cx=${x+88} cy=${y} rx=88 ry=22 fill="${OR}" /><ellipse cx=${x+88} cy=${y} rx=62 ry=14 fill=none stroke=#D49A1B stroke-width=4 /></g>`}}return s};
 o+=m(0,516)+m(1,732)+su(u,4.9,t_(512,540,'2×',130,V,800)+t_(516,592,'la retribuzione',40,K,700)+t_(516,640,'lorda annua',40,K,700));
 return o+su(u,7.8,r(0,684,936,130,V,20)+t_(468,768,'Vale l’importo più basso',56,BI,800,'middle'))},
// 3 due colonne e un tetto: la prima si ferma, la seconda lo supera
u=>{const base=660,S=6.3,lim=base-30*S*1.0;let o=su(u,.2,t_(0,46,'Esempio: danno di 100.000 €',50,K,800));
 const h1=30*S*lis((u-2.9)/.9),h2=70*S*lis((u-5.9)/1.5);o+=p_(`M0 ${base} H936`,'none',K,6);
 if(u>2.7)o+=r(90,base-h1,300,h1,V,10)+su(u,3.6,t_(240,base-54,'30.000 €',62,BI,800,'middle'));
 if(u>5.6)o+=r(546,base-h2,300,h2,RO,10)+su(u,7,t_(696,base-h2+82,'70.000 €',62,BI,800,'middle'));
 const q=an(u,2.2,.6),rot=lis((u-9.2)/.35);o+=q>0?`<g opacity=${q}>${p_(`M0 ${lim-8} H${468*q}`,'none',K,8,'stroke-dasharray="26 18"')}${t_(0,lim-32,'Limite: massimo 30%',40,K,800)}</g>`:'';
 if(rot>0)o+=g_(r(-222,-44,444,88,BI,14,`stroke="${RO}" stroke-width=8`)+t_(0,13,'Il limite non si applica',38,RO,800,'middle'),696,base-150,1+.8*(1-rot),rot,-5);
 return o+su(u,1.9,t_(240,base+62,'Corte dei conti',46,K,800,'middle'))+su(u,5.6,t_(696,base+62,'Giudice civile',46,K,800,'middle')+t_(696,base+112,'sui restanti 70.000 €',36,GR,600,'middle'))},
// 4 orologio dei cinque anni
u=>{let o='';const q=5*lis((u-2.3)/1.6),cx=468,cy=290;for(let i=0;i<5;i++){const a=-Math.PI/2+i*Math.PI*.4+.045,b=a+Math.PI*.4-.09,z=cl(q-i),m=(a+b)/2;o+=p_(arco(cx,cy,220,a,b),'none',L,72,'style="stroke-linecap:butt"');if(z>0)o+=p_(arco(cx,cy,220,a,a+(b-a)*z),'none',V,72,'style="stroke-linecap:butt"');o+=t_(cx+220*Math.cos(m),cy+220*Math.sin(m)+17,i+1,48,z>.5?BI:GR,800,'middle')}
 const a=-Math.PI/2+q*Math.PI*.4;o+=p_(`M${cx+128*Math.cos(a)} ${cy+128*Math.sin(a)} L${cx+172*Math.cos(a)} ${cy+172*Math.sin(a)}`,'none',RO,12);
 o+=t_(cx,cy+24,Math.max(0,Math.floor(q+.001)),160,V,800,'middle')+t_(cx,cy+78,'anni dal fatto',38,K,700,'middle');o=g_(o,0,0,1,an(u,.2));
 const lu=lis((u-4.9)/.4);return o+su(u,4.45,r(0,610,936,170,RT,20)+g_(p_(`M-24 -4 v-18 a24 24 0 0 1 48 0 v${18-0}`,'none',RO,10)+r(-38,-6,76,60,RO,10)+c_(0,22,9,BI),92,682,1.05)+t_(170,676,'Eccezione',36,'#9A3A4B',600)+t_(170,734,'Occultamento doloso del danno',48,RO,800))},
// 5 il foglio del calendario che gira
u=>{const q=lis((u-10.3)/.9),a=an(u,5.1,.6);let o='';if(u<5.4)o+=g_([0,1,2].map(i=>{const x=120+i*250,k=an(u,.6+i*.3);return g_(c_(98,70,46,PEL[i])+`<path d="M10 250 q0 -120 88 -120 q88 0 88 120Z" fill="${[V,OR,K][i]}" />`+r(128,190,96,120,BI,8,`stroke="${L}" stroke-width=4`)+[212,238,264].map(y=>r(144,y,62,9,L,4)).join('')+t_(176,298,'€',26,V,800,'middle'),x,210+(1-k)*50,1,k)}).join('')+su(u,1.9,t_(468,620,'Incarichi con gestione',50,K,800,'middle')+t_(468,680,'di risorse pubbliche',50,K,800,'middle')),0,0,1,1-cl((u-5)/.3));
 if(a>0)o+=g_(calendario('2027','2028',q,560,470),188,56+(1-a)*50,1,a)+`<g opacity=${a}>${t_(468,146,'1° gennaio',62,BI,800,'middle')}</g>`+(q<.5?t_(468,590,'Partenza prevista',42,GR,700,'middle',`opacity=${a}`):t_(468,590,'Rinvio approvato dal Consiglio dei ministri',42,V,800,'middle'));
 return o+su(u,13.25,r(0,640,936,150,RO,20)+t_(468,734,'La responsabilità resta',56,BI,800,'middle'))},
// 6 la tessera si gira e mostra il massimale
u=>{const q=lis((u-3.5)/.7),c=Math.cos(Math.PI*q),w=640,h=350;let o='';const e=an(u,.1,.6);
 const fr=r(-w/2,-h/2,w,h,V,28)+`<clipPath id=ts><rect x=${-w/2} y=${-h/2} width=${w} height=${h} rx=28 /></clipPath><g clip-path="url(#ts)">${c_(w/2-20,h/2+10,190,'#0B7A4B')}${c_(w/2-20,h/2+10,110,'#1D8F5E')}</g>`+t_(-w/2+44,-72,'CISL FP',84,BI,800)+t_(-w/2+46,-22,'Padova Rovigo',38,N,700)+t_(-w/2+46,122,'Tessera di iscrizione',40,BI,700);
 const re=r(-w/2,-h/2,w,h,BI,28,`stroke="${V}" stroke-width=10`)+t_(0,-84,'Massimale a persona',42,GR,700,'middle')+t_(0,48,mi(300000*ez((u-4.0)/1.3))+' €',128,V,800,'middle')+t_(0,120,'compreso nella tessera',38,K,700,'middle');
 o+=`<g opacity=${e} transform="translate(468 ${190+(1-e)*60}) rotate(${-3*(1-q)}) scale(${Math.max(.02,Math.abs(c))} 1)">${c>0?fr:re}</g>`;
 [['Franchigia','Nessuna',6.75],['Massimale aggregato','Nessuno',8.2],['Retroattività','10 anni',10.15],['Giudice civile','Compreso',12.25]].forEach(([a,b,k],i)=>{const x=(i%2)*480,y=410+(i>>1)*204,z=an(u,k),m=mo((u-k-.1)*1.3);if(z>0)o+=g_(r(0,0,456,180,M,18)+c_(70,90,40*m,V)+(m>.3?spunta(68,90,.95*Math.min(m,1)):'')+t_(134,74,a,31,GR,600)+t_(134,132,b,54,V,800),x,y+(1-z)*36,1,z)});return o},
// 7 il telefono esegue i quattro passi
u=>{let o='';const T=[['Entra nella tua|area riservata',.2],['Verifica che la|copertura sia attiva',2.3],['Scarica|il certificato',4.7],['Leggi le|condizioni complete',6]],k=T.filter(x=>u>=x[1]).length-1;
 o+=r(8,8,348,744,'#0C2A1D22',52)+r(0,0,348,744,K,52)+r(16,16,316,712,BI,38)+r(114,30,120,22,K,11)+`<clipPath id=sch><rect x=16 y=16 width=316 height=712 rx=38 /></clipPath><g clip-path="url(#sch)">`+r(16,68,316,84,V,0)+t_(174,122,'mag.fpcisl.it',34,BI,700,'middle');
 const sc=[()=>c_(174,280,58,N)+`<path d="M84 424 q0 -78 90 -78 q90 0 90 78Z" fill="${N}" />`+r(48,464,252,60,M,10)+t_(68,503,'•'.repeat(Math.min(10,Math.max(0,Math.floor((u-.5)*9)))),34,K,800)+r(48,548,252,72,V,12)+t_(174,595,'Accedi',36,BI,800,'middle'),
 ()=>{const q=lis((u-3)/.4);return t_(174,240,'La tua copertura',34,K,800,'middle')+r(74,290,200,104,q>.5?V:L,52)+c_(126+96*q,342,42,BI)+(q>.6?t_(174,474,'ATTIVA',62,V,800,'middle')+g_(c_(0,0,46,V)+spunta(-1,0,1),174,560,mo((u-3.3)*1.4)):'')},
 ()=>{const q=cl((u-4.9)/.8);return r(84,200,180,236,BI,10,`stroke="${V}" stroke-width=6`)+t_(174,258,'Certificato',28,V,800,'middle')+[290,318,346].map(y=>r(112,y,124,10,L,5)).join('')+c_(174,396,22,OR)+p_(`M174 ${478+8*Math.sin(u*8)} v54 m-26 -26 l26 26 l26 -26`,'none',V,12)+r(64,590,220,22,L,11)+r(64,590,220*q,22,V,11)},
 ()=>{let s=t_(174,214,'Condizioni',38,K,800,'middle');const d=-((u-6)*70)%60;for(let i=0;i<9;i++)s+=r(56,262+i*48+d*.8,[236,210,236,180,224][((i%5)+5)%5],14,L,7);return r(16,152,316,580,BI,0)+s+r(16,152,316,84,BI,0)+t_(174,214,'Condizioni',38,K,800,'middle')}];
 if(k>=0)o+=g_(sc[k](),(1-an(u,T[k][1],.35))*(k?316:0),0);o+='</g>';o=g_(o,0,38,1,an(u,.05));
 T.forEach(([s,a],i)=>{const z=an(u,a);if(z<=0)return;const y=48+i*188,on=i==k,l=s.split('|');o+=g_(r(0,0,532,164,on?V:M,18)+t_(48,106,i+1,76,on?N:V,800,'middle')+t_(98,72,l[0],42,on?BI:K,700)+t_(98,124,l[1],42,on?BI:K,700),404+(1-z)*60,y,1,z)});return o},
// 8 contatti sotto l'ombrello
u=>{const q=mo((u-.1)*1.1);return g_(ombrello(q,250),468,290+4*Math.sin(u*1.6),1,an(u,0,.3),2*Math.sin(u*1.2))+su(u,.6,r(0,600,936,104,V,18)+t_(468,670,'fp.padova.rovigo@cisl.it',58,BI,800,'middle'))+su(u,.95,r(0,722,936,94,M,18)+t_(468,786,'mag.fpcisl.it',50,V,800,'middle'))}];
const PEL=['#E9BE98','#C98F63','#F0CDB0'];
