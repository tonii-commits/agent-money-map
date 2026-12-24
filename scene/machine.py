# Builds and renders the ball machine. Needs Python 3.13 and `pip install bpy` (Blender as a Python package).
# python machine.py closed 2300 40 /full/path/closed.png   Other scenes: open, ball, dark, gate, gate-open, shut
import os,sys; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib.py')).read())
import json
from bpy_extras.object_utils import world_to_camera_view as w2c
a=sys.argv; mode,px,spp,out=a[1],int(a[2]),int(a[3]),a[4]   # mode: closed, open, ball, dark
BY=-.52; R=.215
def bez(p0,p1,p2,n=14): return [tuple((1-t)**2*p0[k]+2*(1-t)*t*p1[k]+t*t*p2[k] for k in(0,1)) for t in [i/n for i in range(n+1)]]
def path(pts,r=.45):   # rounded polyline in x,z
    o=[pts[0]]
    for i in range(1,len(pts)-1):
        A,B,Cc=[Vector(p) for p in pts[i-1:i+2]]; u=(A-B); v=(Cc-B); q=min(r,u.length/2.01,v.length/2.01); o+=bez(tuple(B+u.normalized()*q),tuple(B),tuple(B+v.normalized()*q))
    return o+[pts[-1]]
def dense(p,step=.05):
    o=[Vector(p[0])]
    for q in p[1:]:
        q=Vector(q); d=(q-o[-1]).length; n=max(1,int(d/step)); s=o[-1].copy()
        for k in range(1,n+1): o.append(s+(q-s)*k/n)
    return o
P={ 'ask':path([(.95,6.35),(1.7,6.22),(4.5,5.62),(5.2,5.35),(5.2,4.75)],.4),
 'answer':path([(5.2,4.75),(5.0,4.35),(4.4,4.22),(1.95,3.72),(1.45,3.55),(1.45,3.12)],.35),
 'now':path([(5.2,4.75),(5.2,2.75),(4.6,2.5),(2.1,1.98),(1.55,1.85),(1.55,1.36)],.45),
 'wait':path([(5.2,4.75),(5.4,4.35),(6.0,4.24),(7.72,3.9)],.35),
 'done':path([(7.72,3.9),(8.75,3.7),(9.25,3.55),(9.25,1.62)],.35),
 'stop':[(5.2,4.75),(5.2,1.05)] }
def cradle(p,m='#ffffff',lo=-212,hi=-38,ri=.24,ro=.315):
    p=dense(p); n=len(p); K=16; ang=[math.radians(lo+(hi-lo)*i/K) for i in range(K+1)]
    prof=[(ri*math.cos(t),ri*math.sin(t)) for t in ang]+[(ro*math.cos(t),ro*math.sin(t)) for t in reversed(ang)]
    vs=[];fs=[];m0=len(prof)
    for i,q in enumerate(p):
        T=(p[min(n-1,i+1)]-p[max(0,i-1)]).normalized(); N=Vector((-T.y,T.x)); N=N if N.y>0 else -N
        for b,u in prof: vs.append((q.x+N.x*u,BY-b,q.y+N.y*u))
    for i in range(n-1):
        for k in range(m0): a0=i*m0+k; b0=i*m0+(k+1)%m0; fs.append((a0,b0,b0+m0,a0+m0))
    fs.append(tuple(range(m0))); fs.append(tuple(range((n-1)*m0,n*m0)))
    me=bpy.data.meshes.new('c'); me.from_pydata(vs,[],fs); me.update(); import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new('c',me); C.objects.link(o); o.data.materials.append(mat(m,.42,0,0,.3))
    for f in me.polygons: f.use_smooth=True
    me.set_sharp_from_angle(angle=math.radians(40)); b=o.modifiers.new('b','BEVEL'); b.width=.012; b.segments=2; b.limit_method='ANGLE'; b.angle_limit=math.radians(50)
def peg(x,z,m='#ffffff'):
    cyl(x,BY/2-.02,z-.03,.045,.06,m,bev=0).rotation_euler=(math.pi/2,0,0); o=cyl(x,(BY+.2)/2-.06,z-.24,.05,-BY-.1,m,bev=0,rot=(math.pi/2,0,0)); o.location=(x,(BY)/2,z-.3); o=cyl(x,-.03,z,.12,.05,m,bev=.01,rot=(math.pi/2,0,0)); o.location=(x,-.025,z-.3)
def disc(x,y,z,r,d,m,bev=.02,v=96): o=cyl(x,y,z,r,d,m,bev=bev,rot=(math.pi/2,0,0),v=v); o.location=(x,y,z); return o
def shaft(x,z0,z1):
    for s in(-1,1): tube([(x+s*.3,BY+.05,z0),(x+s*.3,BY+.05,z1)],.035,mat('#ffffff',.42,0,0,.3),poly=True)
    z=z1+.25
    while z<z0-.1:
        pts=[(x+.3*math.cos(t),BY+.05-.0+.3*math.sin(t),z) for t in [math.pi*k/14 for k in range(15)]]; tube(pts,.028,'#ffffff'); 
        o=cyl(x,(BY+.35)/2,z-.1,.035,-(BY+.35),'#ffffff',bev=0,rot=(math.pi/2,0,0)); o.location=(x,(BY+.35)/2,z); z+=.62
YEL='#ffcc26'; NAVY='#141b3d'; CORAL='#ff5a3a'
if mode in('closed','open','gate','gate-open','shut'):
    op=mode in('open','gate-open'); solo=mode in('gate','gate-open','shut')
    if solo:
        cradle([q for q in P['wait'] if q[0]>=6.2]+[q for q in P['done'] if q[0]<=9.9 and q[1]>3.6]); peg(6.7,4.1); peg(8.5,3.75)
        bx=8.42 if op else 7.76; sph(bx,BY,3.9-(bx-7.72)*.194,R,mat(CORAL,.18,0,0,1))
    if not solo:
        # tracks
        cut=lambda p,x0,x1:[q for q in p if x0<=q[0]<=x1]
        cradle(P['ask'][:-1][:next(i for i,q in enumerate(P['ask']) if q[0]>4.72)])
        cradle([q for q in P['answer'] if 1.75<=q[0]<=4.55]); cradle([q for q in P['now'] if 1.85<=q[0]<=4.75 and q[1]<2.75])
        cradle([q for q in P['wait'] if q[0]>=5.85]+[q for q in P['done'] if q[0]<=8.72])
        for x,z in((1.5,6.26),(3.9,5.75),(2.4,3.81),(4.1,4.16),(2.5,2.07),(4.2,2.42),(6.4,4.16),(8.45,3.76)): peg(x,z)
        shaft(5.2,3.95,1.62); shaft(9.25,3.1,1.72)
        # start: a speech bubble
        box(.42,-.42,6.85,1.45,.34,.82,'#ffffff',.17); o=cyl(.82,-.25,6.6,.16,.34,'#ffffff',r2=.01,bev=0); o.rotation_euler=(math.pi,0,0); o.location=(.85,-.25,6.78)
        for k in range(3): sph(.8+k*.34,-.45,7.26,.085,CORAL,(1,.6,1))
        # sorter wheel
        disc(5.2,-.1,4.75,.86,.2,'#ffffff',.04); disc(5.2,-.21,4.75,.72,.06,NAVY,.02); disc(5.2,-.25,4.75,.5,.05,'#ffffff',.02)
        for k in range(12):
            t=k/12*6.283; sph(5.2+.61*math.cos(t),-.25,4.75+.61*math.sin(t),.038,mat(YEL,.4,0,.6),(1,.5,1))
        # answer tray: little page with a chart
        def tray(x,z,w=1.5,d=.95,h=.3,back=.5,m='#ffffff',y0=-1.0):
            import bmesh; x0,x1,y1,zb=x-w/2,x+w/2,y0+d,z-.42; t=.08
            box(x0,y0,zb,w,d,.08,m,0)
            box(x0,y0,zb+.08,w,t,h-.08,m,0); box(x0,y1-t,zb+.08,w,t,back-.08,m,0)
            box(x0,y0+t,zb+.08,t,d-2*t,h-.08,m,0); box(x1-t,y0+t,zb+.08,t,d-2*t,h-.08,m,0)
        tray(1.25,3.12); tray(1.35,1.36)
        box(.64,-.32,2.8,.86,.05,1.12,'#ffffff',.03,rot=(-.12,0,0)); 
        for k,(hh,c) in enumerate(((.26,YEL),(.44,YEL),(.34,YEL),(.62,CORAL))): box(.74+k*.17,-.385,3.02,.12,.03,hh,c,.01,rot=(-.12,0,0))
        # label tray: tags
        for k,(c,r) in enumerate(((YEL,-.25),(CORAL,.12),('#8fd6ff',.42))):
            x=.86+k*.3; o=box(x-.17,-.42-k*.07,1.06,.34,.04,.72,c,.05,rot=(-.1,r,0)); o=disc(x+math.sin(r)*.24,-.455-k*.07,1.38+.24*math.cos(r),.045,.03,NAVY,0); box(x-.09,-.445-k*.07,1.2,.18,.012,.035,'#ffffff',0,rot=(-.1,r,0))
        # stop bucket
        o=cyl(5.2,-.55,.42,.5,.74,NAVY,r2=.62,bev=.02,v=72); disc
        cyl(5.2,-.55,1.14,.63,.05,NAVY,bev=.02,v=72); cyl(5.2,-.55,1.165,.55,.03,'#0a0e22',bev=0,v=72)

    # gate + big button
    gz=.62 if op else 0
    for s in(-1,1): box(8.06+s*.0-.04,BY-.36 if s<0 else BY+.3,3.35,.09,.07,1.62,'#ffffff',.02)
    box(8.03,BY-.3,3.62+gz,.09,.6,.62,YEL,.03); box(8.0,BY-.36,4.93,.17,.73,.09,'#ffffff',.02)
    tube([(8.075,BY,4.2+gz),(8.075,BY,5.0)],.03,'#ffffff',poly=True)
    if mode!='shut':
     disc(8.1,-.12,5.75,.92,.24,'#ffffff',.05); disc(8.1,-.26,5.75,.76,.1,NAVY,.03)
     dy=.16 if op else 0; disc(8.1,-.42+dy,5.75,.62,.36,mat('#5fdc8c' if op else YEL,.3,0,.12,.6),.09)
     tube([(7.72,-.62+dy,5.76),(7.98,-.62+dy,5.5),(8.5,-.62+dy,6.02)],.055,NAVY,poly=True)
    if not solo:
        # coins: open box
        x0,x1=8.45,10.05
        tray((x0+x1)/2,.84,x1-x0,1.05,.62,1.0,y0=-1.1)
        g=mat('#ffbf1f',.28,.55); 
        for k in range(120):
            xx=random.uniform(x0+.25,x1-.25); yy=random.uniform(-.92,-.3); h=.62+.5*math.exp(-((xx-9.25)**2)/.22)*random.random()**.5+random.random()*.14
            o=cyl(xx,yy,h,.16,.04,g,bev=.008,v=40,rot=(random.uniform(-.6,.6),random.uniform(-.6,.6),0))
        box(9.0,-1.14,.58,.5,.05,.24,YEL,.03)
    bpy.ops.mesh.primitive_plane_add(size=60,location=(5,0,4),rotation=(math.pi/2,0,0)); g=bpy.context.object; g.is_shadow_catcher=True; g.data.materials.append(mat('#ffffff',.9))
else:
    m=mat(CORAL if mode=='ball' else '#10131f',.18,0,0,1); sph(5.2,BY,4.0,R,m)
    if mode=='dark':
        for s in(-1,1): o=sph(5.2+s*.075,BY-.185,4.03,.032,mat('#ff5a3a',.4,0,2),(1,.6,1.25))
wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; bg=wd.node_tree.nodes.get('Background') or wd.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(.82,.88,1,1); bg.inputs[1].default_value=.66
def area(loc,to,e,sz,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=sz; l.color=col; o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); C.objects.link(o)
area((-3,-9,13),(5,0,3.5),1500,3.0,(1,.95,.88)); area((13,-10,4),(6,0,3.5),300,7,(.8,.87,1))
tgt=Vector((5.25,-.3,3.92)); az,el=math.radians(13),math.radians(15)
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=10.9; co=bpy.data.objects.new('c',cam); co.location=tgt+Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)))*30; co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler(); C.objects.link(co); S.camera=co
S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=spp; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.03; S.cycles.use_denoising=True; S.cycles.max_bounces=6; S.cycles.sample_clamp_indirect=4; S.cycles.caustics_reflective=False; S.cycles.caustics_refractive=False
RY=.76; S.render.resolution_x=px; S.render.resolution_y=round(px*RY); S.render.film_transparent=True; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.view_settings.view_transform='Khronos PBR Neutral'
bpy.context.view_layer.update(); pr=lambda x,y,z:(lambda p:[round(p.x,4),round(1-p.y,4)])(w2c(S,co,Vector((x,y,z))))
if mode=='closed':
    J={k:[pr(q.x,BY,q.y) for q in dense(v,.09)] for k,v in P.items()}; L={'ball':round(R/10.9,4),'button':pr(8.1,-.6,5.75),'rad':round(.66/10.9,4)}
    json.dump({'paths':J,'pos':L},open(os.path.splitext(out)[0]+'.json','w'))
if len(a)>5 or mode in('ball','dark'):
    c=pr(5.2,BY,4.0) if mode in('ball','dark') else None
    b=[c[0]-.024,c[1]-.024/RY,c[0]+.024,c[1]+.024/RY] if c else [float(v) for v in a[5].split(',')]
    S.render.use_border=True; S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=b[0],b[2],1-b[3],1-b[1]; print('BOX',b)
S.render.filepath=out; import time; t=time.time(); bpy.ops.render.render(write_still=True); print('TIME',round(time.time()-t))
