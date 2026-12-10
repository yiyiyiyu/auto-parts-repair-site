import bpy, os
pairs = [
    ("E:/auto/blender/frames3/f_0120.png", "E:/auto/site/assets/img/lesson-tire.jpg"),
    ("E:/auto/blender/frames4/f_0150.png", "E:/auto/site/assets/img/lesson-wiper.jpg"),
    ("E:/auto/blender/frames4/f_0030.png", "E:/auto/site/assets/video/wiper-poster.jpg"),
]
for src, dst in pairs:
    img = bpy.data.images.load(src)
    _ = img.pixels[0]
    img.filepath_raw = dst
    img.file_format = 'JPEG'
    img.save()
    print("saved", dst, os.path.getsize(dst))
    bpy.data.images.remove(img)
