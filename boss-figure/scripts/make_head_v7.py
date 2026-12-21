import sys;sys.path.insert(0,'pylibs')
import trimesh,numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
from trimesh.boolean import union
front=np.load('/tmp/front.npy'); origin=np.array([-22.2,-26.4,0.]); pitch=.2
yf=origin[1]+front*pitch
def depth(x,z):
    fx=(x-origin[0])/pitch; fz=(z-origin[2])/pitch
    ix=np.clip(np.floor(fx).astype(int),0,front.shape[0]-2); iz=np.clip(np.floor(fz).astype(int),0,front.shape[1]-2)
    tx=fx-ix; tz=fz-iz
    return ((yf[ix,iz]*(1-tx)+yf[ix+1,iz]*tx)*(1-tz)+(yf[ix,iz+1]*(1-tx)+yf[ix+1,iz+1]*tx)*tz)
paths=[]
for s in [-1,1]:
    t=np.linspace(0,2*np.pi,900,endpoint=False); e=4.0
    x=s*9.0+6.7*np.sign(np.cos(t))*np.abs(np.cos(t))**(2/e)
    z=23.3+3.4*np.sign(np.sin(t))*np.abs(np.sin(t))**(2/e)
    y=-20.9+0.011*x**2+0.05*(z-24)
    keep=(x*s>4.5)|(z>26.0)|(z<21.4)
    paths.append(np.column_stack([x[keep],y[keep],z[keep]]))
    # temple: from hinge back along side, x follows head side approx
    tt=np.linspace(0,1,260)
    y2=-16.5+15.5*tt
    x2=s*(15.2+0.7*np.sin(np.pi*np.clip(tt*1.15,0,1)))
    z2=25.6-0.3*tt
    paths.append(np.column_stack([x2,y2,z2]))
pts=np.vstack(paths)
print('path pts',pts.shape,'bounds',pts.min(0),pts.max(0))
# voxel addition pitch 0.1
p=0.1; lo=np.array([-18.,-24.,20.]); hi=np.array([18.,2.,29.])
grid=np.mgrid[lo[0]:hi[0]:p,lo[1]:hi[1]:p,lo[2]:hi[2]:p]
coords=grid.reshape(3,-1).T
dist,_=cKDTree(pts).query(coords,workers=-1)
mat=(dist<=0.45).reshape(grid.shape[1:])
print('addition voxels',mat.sum())
add=trimesh.voxel.VoxelGrid(mat,transform=trimesh.transformations.translation_matrix(lo)).marching_cubes
add.apply_scale(p); add.apply_translation(lo)
add=trimesh.smoothing.filter_taubin(add,lamb=0.5,nu=-0.53,iterations=3)
print('add',add.extents,add.is_watertight,len(add.faces))
head=trimesh.load('shef_golova_v6_s_ochkami.stl'); head.apply_translation([-130,-130,0])
out=union([head,add],engine='manifold')
print('out',out.extents,out.bounds,out.is_watertight,len(out.faces))
out.apply_translation([130,130,0])
out.export('shef_golova_v7_ochki_tolshche.stl')
add.apply_translation([130,130,0]); add.export('/tmp/glasses_add.stl')
