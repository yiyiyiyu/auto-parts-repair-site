import bpy, sys, os
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
frames = [int(a) for a in argv] or [30]
sc = bpy.context.scene
sc.render.resolution_x = 1152
sc.render.resolution_y = 648
sc.eevee.taa_render_samples = 20
os.makedirs("E:/auto/blender/preview4", exist_ok=True)
for f in frames:
    sc.frame_set(f)
    sc.render.filepath = f"E:/auto/blender/preview4/w_{f:04d}.png"
    bpy.ops.render.render(write_still=True)
    print("FRAME", f)
