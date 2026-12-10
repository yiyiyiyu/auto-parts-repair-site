import bpy, os, sys

SRC = "E:/auto/blender/frames4"
OUT = "E:/auto/site/assets/video"
os.makedirs(OUT, exist_ok=True)

files = sorted(f for f in os.listdir(SRC) if f.endswith(".png"))
print("frames found:", len(files))

sc = bpy.context.scene
sc.render.resolution_x = 1280
sc.render.resolution_y = 720
sc.render.resolution_percentage = 100
sc.render.fps = 24
sc.frame_start = 1
sc.frame_end = len(files)

se = sc.sequence_editor_create()
strips = getattr(se, "strips", None)
if strips is None:
    strips = se.sequences

st = strips.new_image("seq", os.path.join(SRC, files[0]), 1, 1)
for f in files[1:]:
    st.elements.append(f)
st.frame_final_duration = len(files)
print("strip len", len(st.elements))

sc.render.image_settings.media_type = 'VIDEO'
sc.render.image_settings.file_format = 'FFMPEG'
sc.render.ffmpeg.format = 'MPEG4'
sc.render.ffmpeg.codec = 'H264'
sc.render.ffmpeg.constant_rate_factor = 'HIGH'
sc.render.ffmpeg.ffmpeg_preset = 'GOOD'
sc.render.ffmpeg.gopsize = 12
sc.render.filepath = os.path.join(OUT, "wiper-change.mp4")
for attr, val in (("use_sequencer", True), ("use_compositing", False), ("use_simplify", False)):
    try: setattr(sc.render, attr, val)
    except Exception as e: print("skip", attr, e)

bpy.ops.render.render(animation=True)
print("DONE", os.path.exists(sc.render.filepath))
