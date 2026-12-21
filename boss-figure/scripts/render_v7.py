import sys;sys.path.insert(0,'pylibs')
import trimesh,numpy as np
from PIL import Image,ImageDraw,ImageFont
m=trimesh.load('shef_golova_v7_ochki_tolshche.stl'); m.apply_translation([-130,-130,-26])
# views: (rotation matrix rows for screen x,y,depth), center offset, scale
def render(R,scale,W,H,center=(0,0)):
    v=m.vertices@R.T; pts=np.column_stack([W/2+(v[:,0]-center[0])*scale,H/2-(v[:,1]-center[1])*scale]); depth=v[:,2]
    img=Image.new('RGB',(W,H),(24,26,32)); d=ImageDraw.Draw(img)
    faces=m.faces; normals=m.face_normals@R.T
    # only front-facing-ish
    order=np.argsort(depth[faces].mean(axis=1))
    light=np.array([-0.45,0.55,0.7]); light/=np.linalg.norm(light)
    shade=np.clip(0.32+0.78*np.maximum(normals@light,0),0,1)
    base=np.array([218,170,92.])
    for i in order:
        if normals[i,2]<-0.15: continue
        col=tuple((base*shade[i]).astype(int))
        d.polygon([tuple(pts[j]) for j in faces[i]],fill=col)
    return img
# front: screen x=x, y=z, depth=-y (front larger)
Rf=np.array([[1,0,0],[0,0,1],[0,-1,0.]])
# side (right): screen x=y, y=z, depth=x ; slight angle
a=np.radians(18)
Rs=np.array([[np.sin(a),np.cos(a),0],[0,0,1],[np.cos(a),-np.sin(a),0]])
front=render(Rf,34,1500,1500,center=(0,2))
side=render(Rs,34,1500,1500,center=(-4,2))
front.save('/tmp/v7_front.png'); side.save('/tmp/v7_side.png')
# combined close-up: crop glasses region from front (z ~ -4..2 rel center26 => screen y)
# front center z=28 (center param2+26), glasses z22-28 => y 750..954? compute: H/2-(z-28)*34
crop=front.crop((80,560,1420,1080)).resize((1340,520))
crop2=side.crop((80,560,1420,1080)).resize((1340,520))
out=Image.new('RGB',(1340,1500),(24,26,32))
out.paste(front.resize((750,750)),(0,0)); out.paste(side.resize((750,750)),(590,0))
out.paste(crop,(0,760)); out.paste(crop2,(0,980))
# labels
d=ImageDraw.Draw(out)
try: font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34)
except: font=ImageFont.load_default()
d.text((30,20),'Спереди',fill=(255,255,255),font=font)
d.text((620,20),'Сбоку',fill=(255,255,255),font=font)
d.text((30,775),'Очки крупно',fill=(255,255,255),font=font)
out.save('shef_golova_v7_preview.png')
print('done')
