"""Original procedural 3D art: no external models or textures. Blender headless."""
import bpy, math, json, os, sys, wave, struct, array
from mathutils import Vector
from math import sin,cos,pi
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
import argparse
p=argparse.ArgumentParser();p.add_argument('--story',required=True);p.add_argument('--out',required=True);p.add_argument('--width',type=int,default=360);p.add_argument('--height',type=int,default=640);p.add_argument('--fps',type=int,default=12);p.add_argument('--sample',action='store_true');p.add_argument('--audio-dir');p.add_argument('--scene',type=int);a=p.parse_args(args)
story=json.load(open(a.story));os.makedirs(a.out,exist_ok=True)
M={}
def mat(hex):
 if hex in M:return M[hex]
 v=hex.lstrip('#');rgb=tuple(int(v[i:i+2],16)/255 for i in (0,2,4));m=bpy.data.materials.new(hex);m.diffuse_color=(*rgb,1);M[hex]=m;return m

def finish(o,c,par=None):
 o.data.materials.append(mat(c));o.color=mat(c).diffuse_color
 if par:o.parent=par
 return o

def box(name,loc,scale,c,par=None,bevel=.05):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);finish(o,c,par)
 if bevel:
  m=o.modifiers.new('Rounded edges','BEVEL');m.width=bevel;m.segments=2;m=o.modifiers.new('Normals','WEIGHTED_NORMAL')
  if hasattr(o.data,'use_auto_smooth'):o.data.use_auto_smooth=True
 return o

def ball(name,loc,scale,c,par=None):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,location=loc);o=bpy.context.object;o.name=name;o.scale=scale;finish(o,c,par)
 for poly in o.data.polygons:poly.use_smooth=True
 return o

def cylinder(name,loc,radius,depth,c,par=None,rot=None):
 bpy.ops.mesh.primitive_cylinder_add(vertices=18,radius=radius,depth=depth,location=loc);o=bpy.context.object;o.name=name;finish(o,c,par)
 if rot:o.rotation_euler=rot
 for poly in o.data.polygons:poly.use_smooth=True
 return o

def pivot(name,loc,parent=None):
 o=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(o);o.location=loc;o.parent=parent;return o

def person(spec,x,y):
 skin=spec['skin'];shirt=spec['shirt'];pants=spec['pants'];hair=spec['hair'];r=pivot(spec['name'],(x,y,0));body=pivot('torso',(0,0,1.19),r)
 ball('jacket',(0,0,.36),(.40,.23,.52),shirt,body);ball('neck',(0,0,.89),(.13,.13,.20),skin,body)
 head=pivot('head',(0,0,1.13),body);ball('face',(0,0,.03),(.29,.265,.35),skin,head);ball('hair',(0,.04,.20),(.30,.26,.20),hair,head)
 for i in [-1,1]:
  ball('ear',(i*.29,.005,.02),(.055,.08,.085),skin,head);ball('eye white',(i*.106,-.238,.08),(.076,.040,.058),'#F9F4E6',head);ball('pupil',(i*.106,-.271,.078),(.033,.020,.039),'#2D2C36',head); brow=box('brow',(i*.105,-.254,.17),(.13,.028,.024),hair,head,.01);brow.rotation_euler.y=i*.10
 ball('nose',(0,-.265,.012),(.062,.076,.080),skin,head);mouth=ball('mouth',(0,-.244,-.12),(.098,.035,.028),'#66322C',head);teeth=ball('teeth',(0,-.272,-.109),(.065,.016,.012),'#FFF8EE',head)
 arms=[];legs=[]
 for i in [-1,1]:
  arm=pivot('shoulder',(i*.37,0,.64),body);arm.rotation_euler.y=i*-.18;ball('sleeve',(0,0,-.16),(.15,.15,.23),shirt,arm);elbow=pivot('elbow',(0,0,-.34),arm);ball('forearm',(0,0,-.18),(.115,.115,.23),skin,elbow);ball('hand',(0,0,-.37),(.13,.11,.12),skin,elbow);arms.append((arm,elbow))
  hip=pivot('hip',(i*.17,0,1.19),r);ball('thigh',(0,0,-.28),(.17,.17,.34),pants,hip);knee=pivot('knee',(0,0,-.54),hip);ball('shin',(0,0,-.25),(.14,.14,.29),pants,knee);box('shoe',(0,-.075,-.52),(.33,.46,.19),'#293244',knee,.08);legs.append((hip,knee))
 return r,body,head,mouth,teeth,arms,legs

def tree(x,y):
 cylinder('trunk',(x,y,.65),.10,1.3,'#8D624C');ball('tree crown',(x,y,1.6),(.53,.50,.67),'#4C8D71');ball('foliage',(x+.28,y,1.50),(.35,.36,.46),'#6BA68F')
def window(x,y,z,w=1,h=.8):
 box('frame',(x,y,z),(w,.10,h),'#F4E7D0');box('glass',(x,y-.06,z),(w-.12,.04,h-.12),'#547A94');box('mullion',(x,y-.10,z),(.05,.05,h),'#F4E7D0')
def building(x,y,w,h,c):
 box('building',(x,y,h/2),(w,1.3,h),c,bevel=.07);box('roof',(x,y,h+.08),(w+.18,1.5,.17),'#3D4C60')
 for z in [1.42,2.45]:
  if z<h-.2:window(x,y-.7,z,w*.58,.65)
def bench(x,y):
 box('seat',(x,y,.52),(1.4,.45,.13),'#B77B50');box('back',(x,y+.20,.87),(1.4,.12,.42),'#B77B50');
 for i in [-.53,.53]:box('leg',(x+i,y,.25),(.12,.37,.5),'#4C5058')
def plant(x,y):
 cylinder('pot',(x,y,.19),.26,.38,'#C4805F');
 for i in range(5):ball('leaf',(x+cos(i*1.3)*.22,y+sin(i*1.3)*.15,.48+i%2*.19),(.12,.09,.33),'#52876A')
def chair(x,y):
 box('seat',(x,y,.48),(.55,.53,.10),'#7A695A');box('back',(x,y+.24,.87),(.56,.1,.55),'#7A695A');
 for i in [-.2,.2]:
  for j in [-.19,.19]:box('leg',(x+i,y+j,.23),(.07,.07,.46),'#514B4A')
def table(x,y):
 cylinder('table top',(x,y,.92),.58,.12,'#C88E63');cylinder('pedestal',(x,y,.48),.10,.85,'#52626C');cylinder('foot',(x,y,.08),.31,.10,'#52626C')
 for i in [-.25,.25]:cylinder('cup',(x+i,y-.11,1.05),.07,.17,'#FBEDD8')
def car(x,y):
 box('car body',(x,y,.37),(1.58,.70,.42),'#49759B');box('cabin',(x-.05,y,.68),(.79,.61,.35),'#9DBACB');
 for i in [-.56,.56]:
  for j in [-.34,.34]:cylinder('wheel',(x+i,y+j,.22),.23,.15,'#34333B',rot=(pi/2,0,0))
def environment(loc):
 ground={'street':'#C8B29A','cafe':'#D6C4A8','office':'#CCD3C1','home':'#D8BA9A','school':'#C8BFA2','hospital':'#CEDBDA','market':'#D0C8AD','bus_stop':'#AEB5B5'}.get(loc,'#CBD0C6')
 box('ground',(0,1,-.14),(16,15,.24),ground,bevel=.0)
 if loc in ['street','bus_stop']:
  box('road',(0,2.8,-.015),(16,2.6,.06),'#73808A',bevel=0)
  for x in range(-8,9,2):box('road marking',(x,2.8,.025),(.85,.07,.03),'#F5D691',bevel=0)
  for x,c,w,h in [(-4,'#CC896A',2.6,3.2),(-1.2,'#F2C792',2.3,3.0),(1.5,'#90B2AE',2.4,3.5),(4,'#B48676',2.3,3.0)]:building(x,5,w,h,c)
  tree(-2.7,1.3);tree(2.8,2.0);car(2.8,2.6);bench(-2.8,.6)
  if loc=='bus_stop':box('shelter roof',(0,2,2.6),(2.5,1.2,.15),'#477684');box('panel',(0,2.5,1.4),(2.5,.09,2.1),'#95B7BF')
 elif loc=='cafe':
  box('wall',(0,3,2),(13,.2,4),'#C9997D');window(-2,2.8,2.0,2.2,1.9);window(2,2.8,2,2.2,1.9);table(-2.1,1.3);chair(-2.8,1.3);chair(-1.4,1.3);table(2.3,1.2);chair(1.7,1.2);chair(3,1.2);box('counter',(0,2.6,.62),(2.4,.65,1.24),'#7A6359');plant(-3.4,1);plant(3.5,2.1)
 else:
  box('wall',(0,3.0,2),(13,.2,4),'#A0B8AA' if loc=='office' else '#B4C4C6');window(-2.0,2.82,2.1,2,1.7);window(2,2.82,2.1,2,1.7);plant(-3.2,1.5);plant(3,1.3)
  if loc=='office':
   for x in [-2.1,2.1]:
    box('desk',(x,1.2,.85),(1.45,.68,.13),'#C8A880');box('drawer',(x-.50,1.2,.43),(.34,.58,.8),'#84959E');box('screen',(x,1.42,1.10),(.64,.09,.43),'#34445A');box('screen stand',(x,1.41,.88),(.28,.25,.12),'#455865');chair(x,1.9)
  elif loc=='home':box('sofa',(0,2,.5),(2.3,.85,.9),'#7697A4');table(2,1)
  elif loc=='school':
   for x in [-2,0,2]:table(x,1.5);chair(x,2.2)
   box('board',(0,2.8,2.1),(2.7,.12,1.2),'#527466')
  elif loc=='hospital':box('bed',(1.9,1.7,.6),(2,.9,.22),'#E9EDEA');box('cushion',(2.5,1.7,.8),(.55,.7,.16),'#8AAEB1')
  elif loc=='market':
   for x in [-2.6,2.6]:
    box('shelf',(x,2,1.3),(1.6,.4,2.6),'#A78363');
    for z in [.55,1.2,1.85]:
     for i in range(5):box('package',(x-.64+i*.31,1.73,z),(.23,.23,.33),['#E0A960','#86B5A7','#B87568'][i%3])

def setup_scene():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 sc=bpy.context.scene;sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x=a.width;sc.render.resolution_y=a.height;sc.render.resolution_percentage=100;sc.render.fps=a.fps
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.compression=0;sc.render.film_transparent=False
 sh=sc.display.shading;sh.light='FLAT' if story.get('style')=='toon' else 'STUDIO';sh.studiolight_rotate_z=.4;sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.15;sh.curvature_valley_factor=1.1;sh.show_specular_highlight=True;sh.background_type='WORLD';sc.world.color=(.50,.60,.68);sc.view_settings.view_transform='Standard';sc.display.render_aa='FXAA'
 return sc

def aim(cam,loc,look):cam.location=loc;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler()
def keyed(obj,frame,fields):
 for f in fields:obj.keyframe_insert(data_path=f,frame=frame)
def envelope(path,fps,duration):
 if not path or not os.path.isfile(path):return None
 with wave.open(path) as w:
  data=w.readframes(w.getnframes());rate=w.getframerate();ch=w.getnchannels();width=w.getsampwidth()
 if width!=2:return None
 samples=array.array('h');samples.frombytes(data)
 if sys.byteorder!='little':samples.byteswap()
 if ch<1 or len(samples)%ch:return None
 signal=samples if ch==1 else [sum(samples[i:i+ch])/ch for i in range(0,len(samples),ch)]
 n=max(1,int(rate/fps));rms=[]
 for i in range(0,len(signal),n):
  segment=signal[i:i+n];rms.append(math.sqrt(sum(v*v for v in segment)/len(segment))/32768)
 peak=max(rms or [0])
 return [min(1,max(0,v/(peak*.6))) for v in rms] if peak>0 else [0.0]*len(rms)

def animate(scene,actors,cam,idx):
 frames=round(scene['duration']*a.fps);action=scene.get('action','talk');lines=scene['dialogue'];amps={i:envelope(os.path.join(a.audio_dir,f'{idx}_{i}.wav') if a.audio_dir else None,a.fps,scene['duration']) for i in range(2)}
 for f in range(1,frames+1):
  t=(f-1)/a.fps;frac=t/scene['duration'];swing=sin(t*2*pi*1.4)
  for i,(root,body,head,mouth,teeth,arms,legs) in enumerate(actors):
   side=-1 if i==0 else 1;speaking=next((l for l in lines if l['speaker']==i and l['start']<=t<=l['end']),None);walk=action in ['walk','run'] and t<4.5
   root.location=(side*.68+(t-2.25)*.10 if walk else side*.68,0,0);root.rotation_euler.z=side*-.20+(.06*sin(t*1.1+i));body.location.z=1.19+(.035*abs(swing) if walk else .013*sin(t*2.7+i));head.rotation_euler=(.035*sin(t*2+i),.06*sin(t*1.7+i),.10*sin(t*1.25+i))
   if scene.get('emotion')=='sad':head.rotation_euler.x=.10+.03*sin(t*2)
   for j,(arm,elbow) in enumerate(arms):
    sidearm=-1 if j==0 else 1;arm.rotation_euler=(.40*swing*sidearm if walk else (.25+.16*sin(t*3+i)) if speaking else .05*sin(t*2+i),sidearm*-.18,0);elbow.rotation_euler.x=-.30 if speaking else -.07
    if action=='wave' and j==1 and speaking:arm.rotation_euler.y=-1.75;elbow.rotation_euler.x=.38+.32*sin(t*7)
    if action=='sit':arm.rotation_euler.x=.6
    keyed(arm,f,['rotation_euler']);keyed(elbow,f,['rotation_euler'])
   for j,(hip,knee) in enumerate(legs):
    hip.rotation_euler.x=(.31 if action=='run' else .23)*swing*(-1 if j==0 else 1) if walk else 0;knee.rotation_euler.x=max(0,-hip.rotation_euler.x)*.72 if walk else 0
    if action=='sit':hip.rotation_euler.x=-1.4;knee.rotation_euler.x=1.4;root.location.z=-.43
    keyed(hip,f,['rotation_euler']);keyed(knee,f,['rotation_euler'])
   amp=0
   if speaking:amp=amps[i][f-1] if amps[i] is not None and f-1<len(amps[i]) else .18+.78*abs(sin((t-speaking['start'])*19))
   mouth.scale=(.098*(1+.12*amp),.035,.018+.070*amp);teeth.scale=(.065,.016,.009+.012*amp);keyed(mouth,f,['scale']);keyed(teeth,f,['scale']);keyed(root,f,['location','rotation_euler']);keyed(body,f,['location']);keyed(head,f,['rotation_euler'])
  # Dolly in softly, cuts naturally between locations.
  aim(cam,(.15*sin(frac*pi)+.12*(idx-1),-8.0+.6*frac,3.1-.11*frac),(0,.25,1.40));keyed(cam,f,['location','rotation_euler'])
 return frames

for idx,scene in enumerate(story['scenes']):
 if a.scene is not None and idx!=a.scene:continue
 sc=setup_scene();environment(scene['location']);actors=[person(spec,(-.68 if i==0 else .68),0) for i,spec in enumerate(story['characters'])]
 if scene.get('action')=='sit':chair(-.68,.18);chair(.68,.18)
 bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=5.55 if a.width<a.height else 6.4;cam.data.lens=42
 sc.frame_start=1;sc.frame_end=animate(scene,actors,cam,idx);sc.render.filepath=os.path.join(os.path.abspath(a.out),f's{idx}_');
 if a.sample:sc.frame_set(min(20,sc.frame_end));sc.render.filepath=os.path.join(os.path.abspath(a.out),f'preview_{idx}.png');bpy.ops.render.render(write_still=True)
 else:bpy.ops.render.render(animation=True)
 print(f'STUDYO_SCENE_COMPLETE {idx+1}/{len(story["scenes"])}',flush=True)
