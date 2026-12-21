import sys; sys.path.append('/home/hatch/workspace/3d-model/pylibs')
import trimesh, numpy as np
from PIL import Image, ImageDraw, ImageFont
# bitmap logo
W,H=300,70; img=Image.new('L',(W,H),0); d=ImageDraw.Draw(img)
d.ellipse([8,18,40,50],fill=255)
for a in range(0,360,45):
    import math; x=24+24*math.cos(math.radians(a)); y=34+24*math.sin(math.radians(a)); d.ellipse([x-3,y-3,x+3,y+3],fill=255)
f1=ImageFont.truetype('/home/hatch/workspace/3d-model/Pacifico.ttf',38)
f2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',17)
d.text((52,2),'Schäfer',fill=255,font=f1); d.text((54,48),'ELEKTROTECHNIK',fill=255,font=f2)
logo=np.array(img)>80
# voxel grid 0.25mm
p=0.25; xs=np.arange(-44,44,p); ys=np.arange(-29,29,p); zs=np.arange(0,7.5,p)
X,Y=np.meshgrid(xs,ys,indexing='ij')
inside=(X/44)**2+(Y/29)**2<=1
grid=np.zeros((len(xs),len(ys),len(zs)+6),bool)
grid[:,:,:len(zs)]=inside[:,:,None]
# rim lower: outer ring top lower
rim=(X/42.5)**2+(Y/27.5)**2>1
grid[:,:,int(6/p):][rim]=False
# torso footprint exact: load torso, sample points in boot region
torso=trimesh.load('/home/hatch/workspace/3d-model/shef_tulovische.stl')
torso.apply_translation([-129.75,-126.5,0])  # feet center y=+5
# voxelize torso bottom 3mm
vox=torso.voxelized(p).fill()
pts=vox.points
for x,y,z in pts:
    if z<3.2:
        i=int((x+44)/p); j=int((y+29)/p)
        if 0<=i<len(xs) and 0<=j<len(ys):
            grid[i,j,int(4.5/p):]=False
# logo raised
for yy in range(H):
 for xx in range(W):
  if logo[yy,xx]:
    mx=-28+xx*0.19; my=-26+(H-yy)*0.19
    if (mx/42.5)**2+(my/27.5)**2<0.92:
        i=int((mx+44)/p); j=int((my+29)/p); grid[i,j,int(7.5/p)-2:int(7.5/p)+7]=True
# mesh
from skimage import measure
grid=np.pad(grid,((1,1),(1,1),(1,1)))
verts,faces,_,_=measure.marching_cubes(grid.astype(float),0.5); verts-=1
verts=verts*p+np.array([-44,-29,0]); verts[:,2]-=0
m=trimesh.Trimesh(vertices=verts,faces=faces,process=True)
m.export('/home/hatch/workspace/3d-model/podstavka_schaefer_oval.stl')
print(m.bounds,m.is_watertight)
