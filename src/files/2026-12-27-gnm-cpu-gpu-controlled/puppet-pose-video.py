import math, pathlib, tempfile, time, sys
import numpy as np
import mitsuba as mi
import mediapy as media
from gnm.prediction.fitter import sample_data_loader
from gnm.prediction.models import catalog
from gnm.prediction.predictors import gmr, landmarks
from gnm.prediction.predictors.detectors import iterative_detector
from gnm.prediction.predictors.core import camera
from gnm.prediction.fitter.visualization import openxr_avatar as a, gnm_mesh
from gnm.shape import gnm_numpy
from gnm.shape.conversion.openxr import openxr_conversion
out=pathlib.Path('/mnt/DataLinux/data/gnm-smoke-20261227')
t=time.monotonic()
clip=int(sys.argv[1]) if len(sys.argv)>1 else 1
frames=np.asarray(sample_data_loader.load_sample(f'video/set_{clip:02d}/clip_01.mp4').images,dtype=np.uint8)[::2]
lm=landmarks.LandmarkModel.from_remote(version=gnm_numpy.GNMMajorVersion.V4,variant=gnm_numpy.GNMVariant.HEAD,preset=catalog.LandmarkModelPreset.EDGE_XXS)
boxes=iterative_detector.IterativeDetector(model=lm).predict_from_image(frames[0]); assert boxes
model=gmr.GMRModel.from_remote(version=gnm_numpy.GNMMajorVersion.V4,variant=gnm_numpy.GNMVariant.HEAD,preset=catalog.GMRModelPreset.VIT_LARGE,signature='inference_with_camera_to_image')
h,w=frames.shape[1:3]; expressions=[]; rotations=[]; translations=[]
for start in range(0,len(frames),5):
 batch=list(frames[start:start+5]); rois=[model.roi_from_box(boxes[0]) for _ in batch]
 cam=camera.PinholeIntrinsics.from_image_sizes([(w,h)]*len(batch))
 pred=model.predict_from_rois(batch,rois,camera_to_image=cam.crop(rois))
 expressions.extend(np.asarray(pred.expression)); rotations.extend(np.asarray(pred.rotations)); translations.extend(np.asarray(pred.translation))
 print('predicted',start+len(batch),'/',len(frames),'elapsed',round(time.monotonic()-t,1),flush=True)
expressions=np.asarray(expressions)
converter=openxr_conversion.OpenXRConversion.from_remote(gnm_numpy.GNMMajorVersion.V4)
weights=np.asarray(converter.pca_to_openxr(expressions))
assert weights.shape==(len(frames),68) and np.isfinite(weights).all()
rotations=np.asarray(rotations); translations=np.asarray(translations)
heads,left_eyes,right_eyes=a.compute_relative_head_and_eye_rotations(rotations)
assert np.isfinite(rotations).all() and np.isfinite(translations).all()
np.savez(out/f'puppet-pose-{clip:02d}.npz',expression=expressions,openxr=weights,rotations=rotations,translation=translations,head_matrices=heads)
b=a.load_openxr_avatar_glb('/mnt/DataLinux/data/models/gnm-smoke/avatar/avatar1.glb')
weights=a.align_openxr_weights(weights,b.openxr_names,source_names=converter.output_expression_names)
v=a.OpenXRAvatarVisualizer(bundle=b,image_size=(384,480),spp=4,denoise_strength=0,device=gnm_mesh.RenderDevice.CPU)
eye=np.eye(3,dtype=np.float32)
with tempfile.TemporaryDirectory() as d, gnm_mesh.set_render_device(gnm_mesh.RenderDevice.CPU), media.VideoWriter(out/f'puppet-pose-{clip:02d}.mp4',shape=(480,768),fps=5) as writer:
 bs=[mi.load_dict(a._build_material_bsdf_dict(m,material_index=i,scratch_directory=pathlib.Path(d),max_texture_dim=512)) for i,m in enumerate(b.materials)]
 sensor=mi.load_dict({'type':'perspective','fov':math.degrees(2*math.atan(36/(2*b.focal_length_mm))),'to_world':mi.ScalarTransform4f.look_at(origin=[0,-1,b.target_z+.01],target=[0,0,b.target_z],up=[0,0,1]),'film':{'type':'hdrfilm','width':384,'height':480,'pixel_format':'rgba','rfilter':{'type':'gaussian'}},'sampler':{'type':'independent','sample_count':4}})
 for i in range(len(frames)):
  img=v._render_single_frame(openxr_weights=weights[i],head_rotation_yup=heads[i],left_eye_rotation_yup=left_eyes[i],right_eye_rotation_yup=right_eyes[i],material_bsdfs=bs,sensor=sensor)
  writer.add_image(np.concatenate((frames[i],img),axis=1))
  if i%10==0: print('rendered',i+1,'/',len(frames),flush=True)
print('finished seconds',round(time.monotonic()-t,1),flush=True)
