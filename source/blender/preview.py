import bpy, sys, os, time
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
frames = [int(a) for a in argv] or [30]
sc = bpy.context.scene
sc.render.resolution_x = 1152
sc.render.resolution_y = 648
sc.eevee.taa_render_samples = 20
os.makedirs("E:/auto/blender/preview", exist_ok=True)
for f in frames:
    sc.frame_set(f)
    sc.render.filepath = f"E:/auto/blender/preview/p_{f:04d}.png"
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"FRAME {f} {round(time.time()-t,2)}s")
