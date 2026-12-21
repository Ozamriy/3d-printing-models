import sys, os, json
sys.path.insert(0, '/home/hatch/workspace/3d-model/pylibs')
import trimesh, numpy as np
from trimesh.creation import cylinder, box, annulus
from trimesh.boolean import union, difference, intersection
OUT='/home/hatch/workspace/3d-model/lamp-puck'; os.makedirs(OUT,exist_ok=True)
def cyl(r,h,z=0,x=0,y=0,sections=192):
    m=cylinder(radius=r,height=h,sections=sections); m.apply_translation([x,y,z+h/2]); return m
def bx(sx,sy,sz,x=0,y=0,z=0):
    m=box(extents=[sx,sy,sz]); m.apply_translation([x,y,z+sz/2]); return m
def ann(rin,rout,h,z=0):
    m=annulus(r_min=rin,r_max=rout,height=h,sections=192); m.apply_translation([0,0,z+h/2]); return m
def sector(rin,rout,h,z,ang_deg,width_deg=34):
    a=ann(rin,rout,h,z)
    b=bx(rout*2, rout*np.tan(np.radians(width_deg/2))*2, h+0.2, rout,0,z-0.1)
    s=intersection([a,b])
    s.apply_transform(trimesh.transformations.rotation_matrix(np.radians(ang_deg),[0,0,1]))
    return s
def profile_sector(profile,ang_deg,width_deg=34,steps=24):
    # profile: convex [(r,z),...] CCW in r-z plane; revolve over an angular sector
    angs=np.radians(np.linspace(-width_deg/2,width_deg/2,steps+1))
    verts=[]
    for a in angs:
        for r,z in profile:
            verts.append([r*np.cos(a),r*np.sin(a),z])
    n=len(profile); faces=[]
    for i in range(steps):
        for j in range(n):
            j2=(j+1)%n
            a0=i*n+j; b0=(i+1)*n+j; c0=(i+1)*n+j2; d0=i*n+j2
            faces += [[a0,c0,b0],[a0,d0,c0]]
    for j in range(1,n-1):  # end caps, fan
        faces.append([0,j+1,j])
        base_i=steps*n
        faces.append([base_i,base_i+j,base_i+j+1])
    m=trimesh.Trimesh(vertices=np.array(verts),faces=np.array(faces),process=True)
    if m.volume<0: m.invert()
    m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(ang_deg),[0,0,1]))
    return m

# ===== 1) BOTTOM Ø59x10, wall2 floor2, inner Ø55, ESP inside =====
base=difference([cyl(29.5,10), cyl(27.5,8.1,z=2)])
# snap recess for platform plug z8.0..9.2
base=difference([base, ann(27.5,28.0,1.2,z=8.0)])
ribs=[bx(26.5,1.5,2.5,0,10.25,2),bx(26.5,1.5,2.5,0,-10.25,2),bx(1.5,19,2.5,-12.5,0,2)]
base=union([base]+ribs)
for sgn in (-1,1):
    hole=cylinder(radius=3,height=12,sections=64)
    hole.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))
    hole.apply_translation([0,sgn*29.5,5]); base=difference([base,hole])
    posts=[cyl(2.5,4.5,z=2,x=-9,y=sgn*19,sections=48),cyl(2.5,4.5,z=2,x=9,y=sgn*19,sections=48)]
    legs=[bx(2,3,3.5,-5,sgn*24,2),bx(2,3,3.5,5,sgn*24,2)]
    top=bx(12,3,1.5,0,sgn*24,5.5)  # underside z5.5, tops z7 below platform plug face z7
    base=union([base]+posts+legs+[top])
for x in (-14,14):
    base=difference([base,cyl(2,2.2,z=-0.1,x=x,y=19,sections=40)])
base=difference([base,bx(6,3,2,0,-29.5,9)])  # orientation notch power side

# ===== 2) PLATFORM local z0..7 (assembled z7..14): plug3 + flange4, groove on TOP =====
plat=union([cyl(29.5,4,z=3),cyl(27.3,3.1,z=0)])
# groove r14.5..26.0 = 11.5 wide, depth2.4 from top z7 -> floor z4.6; strip10 flat, diodes UP
groove=difference([cyl(26.0,2.5,z=4.6),cyl(14.5,2.7,z=4.5)])
plat=difference([plat,groove])
# lid plug recess in rim: r26.6..28.4 depth1.8 (z5.2..7), widened bottom r..28.7 z5.2..6.1 for lid snap bumps
plat=difference([plat, ann(26.6,28.4,1.9,z=5.2)])
plat=difference([plat, ann(26.6,28.7,0.9,z=5.2)])
# snap bumps to bottom, diagonals: 45deg chamfers both sides, max r27.65 =
# bottom inner wall r27.5 + 0.15 interference (was r27.8 = 0.30, square edges).
# Visible bump z1.1..2.0 (assembled 8.1..9.0 in recess 8..9.2), flat land z1.45..1.65.
plat_bump_profile=[(27.0,0.8),(27.65,1.45),(27.65,1.65),(27.0,2.3)]
plat=union([plat]+[profile_sector(plat_bump_profile,a) for a in (45,135,225,315)])
# wire hole Ø6 through platform at groove centre ring -Y (y=-20.25): strip wires down to ESP
plat=difference([plat,cyl(3,7.2,z=-0.1,x=0,y=-20.25,sections=48)])
# pry notch flange edge +X
plat=difference([plat,bx(4,10,2.2,29.5,0,5.9)])

# ===== 3) LID local z0..3 (assembled z14..17): diffuser disc 1mm + rim + plug ring down =====
# build in assembled-like orientation: rim ring r26.6..29.5 z0..3, diffuser disc r26.6 z2..3 (1mm), plug ring r26.8..28.2 z-1.6..0
lid=union([ann(26.6,29.5,3,z=0), cyl(26.7,1.0,z=2), ann(26.8,28.2,1.7,z=-1.6)])
# snap bumps outward on plug, diagonals: 45deg chamfers both sides, max r28.55 =
# platform recess entry r28.4 + 0.15 interference (radius unchanged, square edges removed).
# Flat land z-1.35..-1.15 (assembled 12.65..12.85, widened recess 12.2..13.1),
# leading tip r28.3 at plug end z-1.6 clears the r28.4 entry.
lid_bump_profile=[(28.0,-1.6),(28.3,-1.6),(28.55,-1.35),(28.55,-1.15),(28.0,-0.6)]
lid=union([lid]+[profile_sector(lid_bump_profile,a) for a in (45,135,225,315)])
lid=difference([lid,bx(4,10,2.2,29.5,0,1.9)])  # pry notch

# ===== CHECKS assembled: base z0..10, plat z+7, lid z+14 =====
plat_asm=plat.copy(); plat_asm.apply_translation([0,0,7])
lid_asm=lid.copy(); lid_asm.apply_translation([0,0,14])
def ivol(a,b):
    try:
        i=intersection([a,b]); return 0.0 if i is None or len(getattr(i,'faces',[]))==0 else float(i.volume)
    except Exception as e:
        return f'err {e}'
checks={}
for n,m in [('bottom',base),('platform',plat),('lid',lid)]:
    checks[f'{n}_watertight']=bool(m.is_watertight)
    checks[f'{n}_extents']=[round(float(v),2) for v in m.extents]
checks['assembled']='Ø59x17 (bottom10 + platform flange4 above rim + lid3)'
checks['intersection_bottom_platform_mm3']=round(ivol(base,plat_asm),4)
checks['intersection_platform_lid_mm3']=round(ivol(plat_asm,lid_asm),4)
checks['intersection_bottom_lid_mm3']=round(ivol(base,lid_asm),4)
# virtual strip flat on groove floor: annulus r15.5..25.5 (10 wide, centre Ø41), z11.6..13.6 (2 thick, diodes up), diffuser underside z16
strip=ann(15.5,25.5,2.0,z=11.6)
checks['intersection_strip_platform_mm3']=round(ivol(strip,plat_asm),4)
checks['intersection_strip_lid_mm3']=round(ivol(strip,lid_asm),4)
checks['latch_platform_max_r_mm']=27.65; checks['latch_platform_mating_wall_r_mm']=27.5
checks['latch_platform_interference_mm']=round(27.65-27.5,2)
checks['latch_lid_max_r_mm']=28.55; checks['latch_lid_mating_wall_r_mm']=28.4
checks['latch_lid_interference_mm']=round(28.55-28.4,2)
checks['latch_chamfer_deg']=45
checks['groove_width_mm']=11.5; checks['strip_width_mm']=10.0; checks['groove_clearance_mm']=1.5
checks['groove_depth_mm']=2.4; checks['diffuser_thickness_mm']=1.0
checks['strip_top_z']=13.6; checks['diffuser_underside_z']=16.0; checks['air_gap_mm']=2.4
checks['strip_ring_length_mm']=round(2*np.pi*20.5,1)
esp=bx(22.5,18,4,0,0,2); usb=bx(12,12,3,17,0,2.5)
checks['intersection_esp_bottom_mm3']=round(ivol(esp,base),4)
checks['intersection_usb_bottom_mm3']=round(ivol(usb,base),4)
checks['intersection_esp_platform_mm3']=round(ivol(esp,plat_asm),4)
for name,sgn in [('power',-1),('button',1)]:
    c=cylinder(radius=2.5,height=24,sections=48)
    c.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))
    c.apply_translation([0,sgn*29.5,5])
    checks[f'intersection_cable_{name}_bottom_mm3']=round(ivol(c,base),4)
print(json.dumps(checks,indent=1,ensure_ascii=False))
assert all(checks[f'{n}_watertight'] for n in ('bottom','platform','lid'))
for k in ('intersection_bottom_platform_mm3','intersection_platform_lid_mm3','intersection_strip_platform_mm3','intersection_strip_lid_mm3','intersection_esp_bottom_mm3'):
    assert checks[k]<0.01, (k,checks[k])

base.export(f'{OUT}/shayba_smart_v5b_niz.stl')
plat.export(f'{OUT}/shayba_smart_v5b_platforma.stl')  # groove up, plug on bed
# lid print: top face on bed, plug up: flip, z from -1.6..3 -> after flip 0..4.6
pl=lid.copy(); pl.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0])); pl.apply_translation([0,0,3])
pl.export(f'{OUT}/shayba_smart_v5b_kryshka.stl')
parts=[]
for m,x in [(base,-68),(plat,0),(pl,68)]:
    c=m.copy(); c.apply_translation([x,0,0]); parts.append(c)
trimesh.util.concatenate(parts).export(f'{OUT}/shayba_smart_v5b_plate.stl')
with open(f'{OUT}/shayba_smart_v5b_checks.json','w') as f: json.dump(checks,f,indent=1,ensure_ascii=False)
print('exported')
