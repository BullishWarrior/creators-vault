# python gary_face.py   sculpts Gary's head out of smooth blobs and writes gary_head.npz (needs scikit-image). Looks towards -y, chin near z=0
import numpy as np,os; from skimage.measure import marching_cubes
d=.011; X,Y,Z=np.meshgrid(np.arange(-.72,.72,d),np.arange(-.86,.62,d),np.arange(-.26,1.16,d),indexing='ij')
def el(c,r,x=X,y=Y,z=Z): q=np.sqrt(((x-c[0])/r[0])**2+((y-c[1])/r[1])**2+((z-c[2])/r[2])**2); return (q-1)*min(r)
def cap(a,b,r):
    a,b=np.array(a,float),np.array(b,float); v=b-a; h=np.clip(((X-a[0])*v[0]+(Y-a[1])*v[1]+(Z-a[2])*v[2])/(v@v),0,1); return np.sqrt((X-a[0]-h*v[0])**2+(Y-a[1]-h*v[1])**2+(Z-a[2]-h*v[2])**2)-r
def U(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k/4
def D(a,b,k): return -U(-a,b,k)
s=((np.abs(X)/.43)**3.2+(np.abs(Y)/.41)**3.2+(np.abs(Z-.56)/.47)**3.2)**(1/3.2); f=(s-1)*.41 # still the block head underneath
for g in(-1,1):
    f=U(f,el((g*.31,-.17,.26),(.25,.27,.22)),.12); f=U(f,el((g*.285,-.37,.43),(.135,.11,.115)),.07) # jowls, smile cheeks
f=U(f,el((0,-.20,.07),(.25,.22,.14)),.10); f=U(f,el((0,-.06,-.03),(.43,.40,.17)),.06); f=U(f,el((0,-.02,-.17),(.40,.36,.12)),.04) # chin and the second chin
for g in(-1,1): f=U(f,cap((g*.07,-.42,.80+(g>0)*.02),(g*.25,-.37,.815+(g>0)*.05),.056),.06)
b=Z-1.05*X**2 # the mouth is bent upwards like a smile
f=U(f,el((0,-.36,.185),(.33,.155,.125),z=b),.05); f=D(f,el((0,-.50,.185),(.265,.22,.072),z=b),.03)
for g in(-1,1): f=D(f,cap((g*.17,-.50,.42),(g*.37,-.42,.26),.012),.05) # smile folds
f=U(f,el((0,-.43,.62),(.075,.11,.17)),.08); f=U(f,el((0,-.565,.49),(.165,.165,.145)),.06)
for g in(-1,1): f=U(f,el((g*.135,-.50,.45),(.085,.10,.08)),.03); f=D(f,el((g*.068,-.60,.365),(.040,.06,.045)),.02)
EY=[(-.165,-.375,.665,.125,-.10,.55),(.165,-.375,.685,.140,.045,-.25)] # x y z size, how far the lid hangs, slant
for x,y,z,r,l,sl in EY:
    f=D(f,el((x,y-.02,z),(r*1.02,)*3),.03); lid=np.maximum(el((x,y,z),(r*1.17,)*3),-(Z-(z-l*0+(.035 if l<0 else .075)+sl*.25*(X-x)))); f=U(f,lid,.02); f=U(f,np.maximum(el((x,y,z),(r*1.13,)*3),Z-(z-.075)),.02) # lids, bags
for g in(-1,1): # ears like open car doors
    a=g*.95; c,sn=np.cos(a),np.sin(a); xx,yy=X-g*.53,Y-.06; x2,y2=c*xx+sn*yy,-sn*xx+c*yy; f=U(f,el((0,0,.55),(.052,.17,.20),x=x2,y=y2),.05); f=D(f,el((-g*-.0-g*0+.0,-.0,.55),(.030,.105,.135),x=x2+g*(-.055),y=y2),.03)
f=D(f,cap((-.25,-.47,1.0),(.25,-.47,1.0),.03),.05); f=U(f,el((.36,-.33,.25),(.035,.035,.035)),.01) # forehead, mole
V,F,_,_=marching_cubes(f,0,spacing=(d,)*3); V+=[-.72,-.86,-.26]; np.savez_compressed(os.path.dirname(os.path.abspath(__file__))+'/gary_head.npz',v=V.astype('f4'),f=F.astype('i4')); print(len(V),V.min(0),V.max(0))
