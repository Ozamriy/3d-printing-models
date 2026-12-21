import sys;sys.path.insert(0,'pylibs')
import trimesh,numpy as np
from scipy.ndimage import binary_dilation,distance_transform_edt
from trimesh.boolean import union
d=np.load('/tmp/v6vox.npz'); mat=d['mat']; origin=d['origin']; pitch=float(d['pitch'])
front=np.load('/tmp/front.npy'); mask=np.load('/tmp/mask15.npy')
X=origin[0]+np.arange(mat.shape[0])[:,None,None]*pitch
Y=origin[1]+np.arange(mat.shape[1])[None,:,None]*pitch
Z=origin[2]+np.arange(mat.shape[2])[None,None,:]*pitch
front_y=origin[1]+front*pitch
# distance in xz to frame mask (mm)
dist_xz=distance_transform_edt(~mask)*pitch
near_front=np.broadcast_to(dist_xz[:,None,:]<=0.4,mat.shape)
depth_from_front=Y-np.broadcast_to(front_y[:,None,:],mat.shape)
bottom=(np.abs(X)>2.5)&(np.abs(X)<15.8)&(Z>20.6)&(Z<22.6)
frame=mat & (np.abs(X)<17) & (Z>20.4)&(Z<28.6) & (Y<-12) & (depth_from_front<=1.2) & (near_front|bottom)
# temples: outer side band
temple=mat & (np.abs(X)>14.8) & (Z>23.8)&(Z<27.2) & (Y>-18)&(Y<1)
frame=frame|temple
print('frame vox',frame.sum())
dil=binary_dilation(frame,structure=np.ones((3,3,3)))
add_vox=dil & ~mat
# restrict addition to glasses neighbourhood, avoid helmet/hair far areas
add_vox &= (np.abs(X)<18)&(Z>19.8)&(Z<29.2)&(Y<2)
print('add vox',add_vox.sum())
add=trimesh.voxel.VoxelGrid(add_vox,transform=trimesh.transformations.translation_matrix(origin)).marching_cubes
add.apply_scale(pitch); add.apply_translation(origin)
add=trimesh.smoothing.filter_taubin(add,lamb=0.5,nu=-0.53,iterations=2)
print('add',add.extents,add.is_watertight,len(add.faces))
head=trimesh.load('shef_golova_v6_s_ochkami.stl'); head.apply_translation([-130,-130,0])
out=union([head,add],engine='manifold')
print('out',out.extents,out.bounds,out.is_watertight,len(out.faces))
out.apply_translation([130,130,0]); out.export('shef_golova_v7_ochki_tolshche.stl')
