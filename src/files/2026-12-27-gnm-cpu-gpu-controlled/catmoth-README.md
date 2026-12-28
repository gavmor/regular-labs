# Cat Moth GNM facial puppet — 2026-12-27

`catmoth-puppet-30s.mp4`: 30.000 seconds, 150 frames, 5 fps, 768x480 H.264/yuv420p. SHA-256 `f3af9d36401497d8986a87e749e83fedf215df59f7f51584e9bb1829f9c4e7bb`. ffprobe counted 150 frames; ffmpeg decoded the whole video without error. Left is source imagery from the existing pose video, right is the Cat Moth puppet. Three distinct 10-second GNM sample clips, not a continuous 30-second take. Source provenance and upstream limitations: `puppet-pose-README.md`.

## Asset and license

Cat Moth by Polygonal Mind / Open Source Avatars, https://vtubeme.com/free-vrm-avatars/cc0/cat-moth . Actual `cat-moth.vrm` downloaded from https://vtubeme.com/media/free/cc0/cat-moth/cat-moth.vrm to `/mnt/DataLinux/data/models/cat-moth.vrm` (3,572,974 bytes, SHA-256 `840ee3a67c20a4f22c4bf6e7722370574999933a50352aba6ad001671aeb4f89`). Listing and VRM embedded metadata state CC0 1.0 and allow redistribution/modification. VRM metadata author is a wallet identifier, reference opensourceavatars.com; listing identifies Polygonal Mind. The file actually imports in Blender, with Head and Neck bones and 11 mesh morph targets: joy, happy, sorrow, angry, blink_R, blink_L, u, o, i, e, a. VRM blendshape mapping explicitly binds separate blink, vowels and four emotions. It is NOT a 52-ARKit rig.

## Method and limitations

`catmoth-render.py` imports the real VRM with Blender bpy 4.5.18 and reuses previously saved GNM/OpenXR and relative head matrices from three `puppet-pose-0*.npz` files. It maps left/right eyes_closed to corresponding blink shapes, jaw_drop to A, mean lip_corner_puller to joy, mean brow_lowerer to angry, mean lip_corner_depressor to sorrow, and mean lip_pucker to O. The conversion from detailed OpenXR signals to whole-face emotion shapes is heuristic and can overlap; this is not validated expression tracking or a faithful ARKit mapping. Head rotations are relative to each clip's first frame; no root translation. Rendering is Cycles CPU, CUDA hidden, 8 samples, 384x480. The T-pose body is not animated. Three input samples are synthetic Veo subjects, not the user's footage; ROI is fixed. Five fps is visibly limited.

`catmoth-expression-extremes.png` shows peak input jaw, smile, each eye blink, brow and sorrow frames. Inspection shows changes in pose, mouth and eyelids; peak blinking and brow co-occur so this does not establish isolated control, accurate tracking or that emotions match the human. No assessment of aesthetic quality beyond visible render. NPZ signals: peak jaw 1.000, mean smile .390, left/right blink .671/.636, mean brow lowerer .840, mean lip depressor .961. These are input values, not tracking accuracy measurements.

Reproduce: `CUDA_VISIBLE_DEVICES=-1 cat-bpy-venv/bin/python catmoth-render.py 150`; then `ffmpeg -framerate 5 -i catmoth-frames/%04d.png -i puppet-pose-30s.mp4 -filter_complex '[1:v]crop=384:480:0:0[left];[left][0:v]hstack=inputs=2[v]' -map '[v]' -an -c:v libx264 -pix_fmt yuv420p -movflags +faststart catmoth-puppet-30s.mp4`. `venv/bin/python catmoth-extremes.py` creates contact sheet. No GPU used and no GPU lock bypassed.

## Other candidates

ThreeDee Business Bull listing advertises 52 ARKit keys and free Gumroad checkout, but its Standard Commercial license restricts redistribution and prohibits evaluation of ML models using the asset or derived renders; it is not CC0/open. No file was obtained, no rig claim independently verified, and no Gumroad checkout was performed. Browser automation was blocked in unattended mode. Sources: https://www.threedee.design/products/3d-models/cartoon-business-bull-mascot/ and https://www.threedee.design/license/ .

Broadside 2037's CC0 wolf pack (https://broadside2037.itch.io/free-vrchat-avatars-wolf) downloaded to `/mnt/DataLinux/data/models/wolf-cc0-glb.zip` and `wolf-cc0-vrm.zip`; embedded README states CC0. Wulf actually has 17 morph targets, with VRM bindings for vowels, separate blinks and emotions, but preview shows a human wearing a coyote helmet, not a non-human creature. Excluded for this task. The GLB morph targets lack names, but are present in primitive target arrays: do not treat absent targetNames as absence of morphs.
