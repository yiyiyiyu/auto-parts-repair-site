import bpy, os
img = bpy.data.images.load("E:/auto/blender/frames3/f_0026.png")
_ = img.pixels[0]
img.filepath_raw = "E:/auto/site/assets/video/poster.jpg"
img.file_format = 'JPEG'
bpy.context.scene.render.image_settings.quality = 88
img.save()
print("poster ok", os.path.getsize("E:/auto/site/assets/video/poster.jpg"))
