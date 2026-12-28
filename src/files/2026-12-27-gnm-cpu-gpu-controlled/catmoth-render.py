import bpy, numpy as np, sys, json
from mathutils import Vector,Matrix
from pathlib import Path
D=Path('/mnt/DataLinux/data/gnm-smoke-20261227')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/mnt/DataLinux/data/models/cat-moth.vrm')
rig=bpy.data.objects['Armature']; mesh=bpy.data.objects['Avatars_CatMoth_Low2']; bpy.data.objects['Icosphere'].hide_render=True
scene=bpy.context.scene; scene.render.engine='CYCLES'; scene.cycles.device='CPU'; scene.cycles.samples=8
scene.render.threads_mode='FIXED'; scene.render.threads=6
scene.render.resolution_x=384; scene.render.resolution_y=480; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'; scene.world=bpy.data.worlds.new('World'); scene.world.color=(0.16,0.16,0.16)
target=Vector((0,0,1.18))
bpy.ops.object.camera_add(location=(0,3,1.18)); cam=bpy.context.object
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.type='ORTHO'; cam.data.ortho_scale=.95; scene.camera=cam
for loc,power,size in [((0,2,3),100,3),((-2,2,1.7),80,2),((2,1,2),60,2)]:
 bpy.ops.object.light_add(type='AREA',location=loc); light=bpy.context.object; light.data.energy=power; light.data.shape='DISK'; light.data.size=size; light.rotation_euler=(target-light.location).to_track_quat('-Z','Y').to_euler()
head=rig.pose.bones['Head']; head.rotation_mode='QUATERNION'; rest=head.bone.matrix_local.to_3x3(); B=Matrix(((1,0,0),(0,0,-1),(0,1,0)))
keys=mesh.data.shape_keys.key_blocks
names=json.load(open('/mnt/DataLinux/data/models/gnm-smoke/mappers/openxr/http/v4_0/tflite/gnm_head_pca_to_openxr/metadata.json'))['output_expression_names']; idx={n:i for i,n in enumerate(names)}
out=D/'catmoth-frames'; out.mkdir(exist_ok=True); limit=int(sys.argv[1]) if len(sys.argv)>1 else 150; count=0
for clip in range(1,4):
 data=np.load(D/f'puppet-pose-{clip:02}.npz'); weights=data['openxr']; heads=data['head_matrices']
 for i,w in enumerate(weights):
  if count>=limit: break
  h=Matrix(heads[i].tolist()); world=B@h@B.transposed(); head.rotation_quaternion=(rest.transposed()@world@rest).to_quaternion()
  def avg(a,b): return float(np.clip((w[idx[a]]+w[idx[b]])/2,0,1))
  def setv(n,v): keys['blendShape2.'+n].value=float(np.clip(v,0,1))
  setv('blink_L',w[idx['eyes_closed_l']]); setv('blink_R',w[idx['eyes_closed_r']])
  setv('a',w[idx['jaw_drop']]); setv('joy',avg('lip_corner_puller_l','lip_corner_puller_r'))
  setv('angry',avg('brow_lowerer_l','brow_lowerer_r')); setv('sorrow',avg('lip_corner_depressor_l','lip_corner_depressor_r'))
  setv('o',avg('lip_pucker_l','lip_pucker_r'))
  scene.render.filepath=str(out/f'{count:04}.png'); bpy.ops.render.render(write_still=True)
  print('FRAME',count,'jaw',w[idx['jaw_drop']],'smile',avg('lip_corner_puller_l','lip_corner_puller_r'),'blinkL',w[idx['eyes_closed_l']],'blinkR',w[idx['eyes_closed_r']],flush=True); count+=1
print('DONE',count,flush=True)
