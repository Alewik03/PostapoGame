"""Tlo menu (16 klatek jasnosci lampy) i czcionka. Uzycie: python make_menu.py Sprites/UI"""
import sys
OUT=sys.argv[1] if len(sys.argv)>1 else "."
import numpy as np
from PIL import Image
W,H=320,180
def C(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)])/255.
PAL=np.array([C(c) for c in """#050608 #0a0d10 #10151a #171e22 #20292b #2b3735 #384842 #4a5c50 #617362 #7f8f78 #a2ad90 #c6c9a8 #e8e4c6
#0d1622 #152536 #213a4c #34586a #557f8c #8bb0b0 #140708 #260b0c #42100f #651816 #8c241d #b83a2a #dc6a45
#1c140d #33241a #523b28 #7a5a3a #a8834f #d8b26a #f5dd8c #fff6c8 #122014 #1e3a22 #336035 #5c9450""".split()])
B=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.-.47
def piksele(rgb,moc=.05,pal=PAL):
    """zamiana na mala palete z ditheringiem"""
    h,w=rgb.shape[:2]; d=np.tile(B,(h//4+1,w//4+1))[:h,:w,None]; x=np.clip(rgb,0,1); x=np.clip(x+d*moc*(.35+1.6*np.sqrt(x.max(2,keepdims=True))),0,1)
    g=np.array([.9,1.1,.8]); q=((np.sqrt(x)[:,:,None]-np.sqrt(pal)[None,None])**2*g).sum(3).argmin(2); return Image.fromarray((pal[q]*255).round().astype('uint8'))
def szum(x,y,s=0):
    """gladki szum 2D, 0..1"""
    xi,yi=np.floor(x).astype(int),np.floor(y).astype(int); fx,fy=x-xi,y-yi; fx=fx*fx*(3-2*fx); fy=fy*fy*(3-2*fy)
    def r(a,b): return np.modf(np.abs(np.sin(a*127.1+b*311.7+s*74.7)*43758.5453))[0]
    return (r(xi,yi)*(1-fx)+r(xi+1,yi)*fx)*(1-fy)+(r(xi,yi+1)*(1-fx)+r(xi+1,yi+1)*fx)*fy
def fbm(x,y,s=0,o=4): return sum(szum(x*2**k,y*2**k,s+k)*.5**(k+1) for k in range(o))/(1-.5**o)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
from scipy.ndimage import gaussian_filter as gf
# kamera nisko w korytarzu 4 x 3 m
def L(p): return np.sqrt((p*p).sum(-1))
o=np.array([-.35,1.05,0.]); bx,by=np.meshgrid(np.arange(W),np.arange(H)); x=(bx+.5-W*.54)/H*2; y=-(by+.5-H*.50)/H*2; k=np.stack([x*.72,y*.72,np.ones_like(x)],-1); k/=L(k)[...,None]
TX=np.where(k[...,0]>0,(2-o[0])/np.maximum(k[...,0],1e-6),(-2-o[0])/np.minimum(k[...,0],-1e-6)); TY=np.where(k[...,1]>0,(3-o[1])/np.maximum(k[...,1],1e-6),-o[1]/np.minimum(k[...,1],-1e-6)); TZ=24/k[...,2]
t=np.minimum(np.minimum(TX,TY),TZ); p=o+k*t[...,None]; px,py,pz=p[...,0],p[...,1],p[...,2]; sc=(TX<=TY)&(TX<=TZ); pion=(TY<TX)&(TY<=TZ); podl=pion&(k[...,1]<0); suf=pion&~podl
n=np.zeros((H,W,3)); n[...,0]=np.where(sc,-np.sign(k[...,0]),0); n[...,1]=np.where(podl,1,np.where(suf,-1,0)); n[...,2]=np.where(~sc&~pion,-1,0)
brud=fbm(px*2.3+pz*1.1,py*2.1+pz*.7,4); br2=fbm(pz*3+px*4,py*4+px*3,9)
kol=np.zeros((H,W,3))
# podloga
kf=((np.floor(px/.5)+np.floor(pz/.5))%2); fg=(np.minimum(np.mod(px,.5),np.mod(pz,.5))<.025); pk=np.where(kf[...,None]>0,C("#7e8676"),C("#59635b"))*(.45+.8*brud)[...,None]; pk=np.where(fg[...,None],pk*.45,pk)
sl=np.exp(-((px-.35-.25*np.sin(pz*.9))/(.26+.10*np.sin(pz*3)))**2)*ss(2.,3.2,pz)*ss(.28,.5,br2+.12); pk=pk*(1-sl)[...,None]+C("#2a0505")*sl[...,None]
# sciany: lamperia, pasek, odpadajaca farba, zacieki, drzwi
g=np.where((py<1.35)[...,None],C("#3f5f52"),C("#8f957f")); g=np.where((np.abs(py-1.38)<.035)[...,None],C("#20302c"),g); od=(fbm(pz*1.7+px*9,py*2.2,15)>.60); g=np.where(od[...,None],C("#77705c")*.8,g)
zac=ss(.52,.8,fbm(pz*6+px*5,py*.45,17))*ss(.2,2.8,py); g=g*(1-.65*zac)[...,None]*(.5+.7*brud)[...,None]
for z0,s in ((3.2,1),(5.1,-1),(8.2,1),(9.8,-1),(13.2,1),(14.6,-1)):
    u=(pz-z0)/1.15; w=(np.sign(px)==s)&(u>-.06)&(u<1.06)&(py<2.28); g=np.where(w[...,None],C("#23302e"),g); w=(np.sign(px)==s)&(u>0)&(u<1)&(py<2.2); kd=C("#4c6a66")*(.55+.6*brud)[...,None]
    if z0 in (5.1,8.2): kd=kd*0+.004                                                   # otwarte, czarne wejscia
    okno=(np.abs(u-.5)<.2)&(py>1.45)&(py<1.95); kd=np.where((w&okno)[...,None],C("#0c1416"),kd); g=np.where(w[...,None],kd,g)
# krwawy slad dloni i smuga na lewej scianie
for z0,y0,s in ((3.9,1.35,-1),(4.2,1.18,-1),(6.9,1.3,1)):
    d=np.full(t.shape,9.)
    dz,dy=pz-z0,py-y0; d=np.minimum(d,np.hypot(dz/.10,dy/.085)-1)
    for i in range(4): a=-.5+.33*i; d=np.minimum(d,(np.abs(dz*np.cos(a)-dy*np.sin(a)-0)*1/.022-1)*((dz*np.sin(a)+dy*np.cos(a)>0)&(dz*np.sin(a)+dy*np.cos(a)<.24))+9*(~((dz*np.sin(a)+dy*np.cos(a)>0)&(dz*np.sin(a)+dy*np.cos(a)<.24))))
    sm=((np.abs(dz)<.09)&(dy<0)&(dy>-.8)&(szum(pz*28,py*1.2,3)>.5)); g=np.where(((d<0)|sm)[...,None]&(np.sign(px)==s)[...,None],C("#7a0f0d"),g)
ks=C("#7b8074")*(.5+.6*brud)[...,None]; ks=np.where((np.minimum(np.mod(px,1.),np.mod(pz,1.))<.03)[...,None],ks*.4,ks); brak=(szum(np.floor(px)+3,np.floor(pz)+7,2)>.78); ks=np.where(brak[...,None],C("#07090a"),ks)
kol=np.where(podl[...,None],pk,np.where(suf[...,None],ks,np.where(sc[...,None],g,C("#1a2022"))))

# ---- swiatlo: ta sama lampa co wczesniej, ale czerwona. Kazda klatka = inna moc lampy.
PAL2=np.concatenate([PAL,np.array([C(c) for c in "#030304 #0d0506 #1a0709 #34090b #55110f #7a1814 #9f2219 #cc3a24 #ea5a36 #ff8a58 #ffc094 #2c1512 #4a211a #6e3324 #934a31".split()])])
im0=kol*C("#2c5060")*.13*(1.1-.5*ss(2,12,pz))[...,None]                                     # prawie ciemno: tylko zarys
def lampa(z,moc,c):
    l=np.array([0,2.72,z])-p; r=L(l); f=np.clip((n*l).sum(-1)/r,0,1)*.9+.10; f=np.where(suf,.10+.55*np.exp(-((px/1.1)**2+((pz-z)/.8)**2)),f); return kol*C(c)*(f*moc/(.45+r**2*.42))[...,None]
R1=lampa(5.6,3.6,"#ff4a30")+lampa(12.5,.9,"#ff3020")+kol*C("#ff3a24")*.05
R1=R1*np.exp(-np.maximum(pz-5,0)*.05)[...,None]
lam=suf&(np.abs(px)<.62)&(np.abs(pz-5.6)<.13); opr=suf&(np.abs(px)<.70)&(np.abs(pz-5.6)<.19); la2=suf&(np.abs(px)<.62)&(np.abs(pz-12.5)<.16)
g1=gf(lam.astype(float),3)*1.0+gf(lam.astype(float),11)*1.5; vig=(ss(1.5,.45,np.hypot((bx-W*.54)/W*1.6,(by-H*.5)/H*1.25))*.75+.25)[...,None]
def klatka(m):
    im=im0+R1*m; im=np.where(opr[...,None],C("#141a1c")*(.35+m*.8),im); im=im*vig*1.7; im=im+(g1*m*.75)[...,None]*C("#ff4a2c")
    zar=m**.6; im=np.where(lam[...,None],C("#1a0d0d")*(1-zar)+(C("#ff5a34")*(1-m)+C("#ffd9b0")*m)*zar,im); im=np.where(la2[...,None],C("#0a0707")+C("#ff5a34")*zar*.8,im)
    return piksele(im,.045,PAL2)
K=16; ark=Image.new('RGB',(W*4,H*4))
for i in range(K): ark.paste(klatka((i/(K-1))**1.6),((i%4)*W,(i//4)*H))
ark.save(f'{OUT}/menu_korytarz.png')

# ---- czcionka pikselowa 5x7: wielkie i male litery wygladaja tak samo
Z={"A":"01110 10001 10001 11111 10001 10001 10001","B":"11110 10001 10001 11110 10001 10001 11110","C":"01110 10001 10000 10000 10000 10001 01110","D":"11110 10001 10001 10001 10001 10001 11110",
"E":"11111 10000 10000 11110 10000 10000 11111","F":"11111 10000 10000 11110 10000 10000 10000","G":"01110 10001 10000 10111 10001 10001 01110","H":"10001 10001 10001 11111 10001 10001 10001",
"I":"111 010 010 010 010 010 111","J":"00111 00001 00001 00001 10001 10001 01110","K":"10001 10010 10100 11000 10100 10010 10001","L":"10000 10000 10000 10000 10000 10000 11111",
"M":"10001 11011 10101 10101 10001 10001 10001","N":"10001 11001 11001 10101 10011 10011 10001","O":"01110 10001 10001 10001 10001 10001 01110","P":"11110 10001 10001 11110 10000 10000 10000",
"Q":"01110 10001 10001 10001 10101 10010 01101","R":"11110 10001 10001 11110 10100 10010 10001","S":"01111 10000 10000 01110 00001 00001 11110","T":"11111 00100 00100 00100 00100 00100 00100",
"U":"10001 10001 10001 10001 10001 10001 01110","V":"10001 10001 10001 10001 01010 01010 00100","W":"10001 10001 10001 10101 10101 11011 10001","X":"10001 10001 01010 00100 01010 10001 10001",
"Y":"10001 10001 01010 00100 00100 00100 00100","Z":"11111 00001 00010 00100 01000 10000 11111","Ł":"01000 01000 01010 01100 11000 01000 01111",
"0":"01110 10001 10011 10101 11001 10001 01110","1":"010 110 010 010 010 010 111","2":"01110 10001 00001 00110 01000 10000 11111","3":"11110 00001 00001 01110 00001 00001 11110","4":"00010 00110 01010 10010 11111 00010 00010",
"5":"11111 10000 11110 00001 00001 10001 01110","6":"01110 10000 10000 11110 10001 10001 01110","7":"11111 00001 00010 00100 00100 01000 01000","8":"01110 10001 10001 01110 10001 10001 01110","9":"01110 10001 10001 01111 00001 00001 01110",
".":"0 0 0 0 0 0 1",",":"00 00 00 00 00 01 10","!":"1 1 1 1 1 0 1","?":"01110 10001 00001 00110 00100 00000 00100","-":"000 000 000 111 000 000 000",":":"0 0 1 0 0 1 0","'":"1 1 0 0 0 0 0","(":"01 10 10 10 10 10 01",")":"10 01 01 01 01 01 10","\"":"101 101 000 000 000 000 000","/":"001 001 010 010 010 100 100","&":"01100 10010 10100 01000 10101 10010 01101"," ":"000 000 000 000 000 000 000"}
def znak(z):
    """zwraca (piksele wzgledem litery 5x7, szerokosc)"""
    baza={"Ą":"A","Ć":"C","Ę":"E","Ń":"N","Ó":"O","Ś":"S","Ź":"Z","Ż":"Z"}.get(z,z); q=Z[baza].split(); s=len(q[0]); p={(x,y) for y,r in enumerate(q) for x,v in enumerate(r) if v=="1"}
    if z in "ĆŃÓŚŹ": p|={(3,-3),(2,-2)}
    if z=="Ż": p|={(2,-2)}
    if z in "ĄĘ": p|={(3,7),(4,8)}
    return p,s
def czcionka():
    zn=list(Z)+list("ĄĆĘŃÓŚŹŻ"); im=Image.new("RGBA",(8*16,12*((len(zn)+15)//16)),(255,255,255,0)); L_=[]
    for i,z in enumerate(zn):
        X,Y=i%16*8,i//16*12; p,s=znak(z)
        for a,b in p: im.putpixel((X+a,Y+b+3),(255,255,255,255))
        for kod in {ord(z),ord(z.lower())}: L_.append(f"char id={kod} x={X} y={Y} width={s} height=12 xoffset=0 yoffset=0 xadvance={s+1} page=0 chnl=15")
    im.save(f"{OUT}/czcionka_menu.png"); open(f"{OUT}/czcionka_menu.fnt","w",encoding="utf8",newline="\n").write(f'info face="Menu" size=12 bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=0 aa=1 padding=0,0,0,0 spacing=1,1\ncommon lineHeight=12 base=10 scaleW={im.width} scaleH={im.height} pages=1 packed=0\npage id=0 file="czcionka_menu.png"\nchars count={len(L_)}\n'+"\n".join(L_)+"\n")
czcionka()
