# Blender 源文件 · Blender Sources

两条教程视频的完整可复现工程。视频不是剪辑出来的，是 **Blender 5.3 + Python 程序化搭建场景**后逐帧渲染的。

## 文件

| 文件 | 说明 |
|---|---|
| `tire_v3.blend` | 换轮胎场景（11 MB），含车辆、剪式千斤顶、断力杆、螺母动画、机位与字幕 |
| `wiper.blend` | 换雨刮场景（164 KB），含风挡曲面、雨刮臂、J 形挂钩与卡扣 |
| `build3.py` | 换胎场景的构建脚本：几何 + 动画 + 机位 + 字幕，全部代码化 |
| `build4.py` | 雨刮场景的构建脚本 |
| `lib_base.py` | 通用工具：材质、关键帧、可见性、时间线常量 |
| `lib_geo.py` | 几何工具：断面放样、旋转体、车顶面片 |
| `models/ferrari.glb` | 换胎片用的车辆模型（three.js 示例资产） |
| `encode3.py` / `encode4.py` | 把 PNG 序列编码成 MP4（VSE + FFmpeg） |
| `preview.py` / `preview4.py` | 渲染单帧抽查 |
| `poster3.py` / `thumbs.py` | 导出封面与教程缩略图 |

## 重新出片

```bash
# 1. 重建场景（改了 build*.py 才需要）
blender -b --factory-startup --python build3.py     # 生成 tire_v3.blend
blender -b --factory-startup --python build4.py     # 生成 wiper.blend

# 2. 渲染帧序列（672 帧 / 504 帧）
blender -b tire_v3.blend -a
blender -b wiper.blend -a

# 3. 编码
blender -b --factory-startup --python encode3.py    # → tire-change.mp4
blender -b --factory-startup --python encode4.py    # → wiper-change.mp4
```

渲染参数：EEVEE、1280×720、24 fps、48 采样。RTX 5060 上约 0.4 s/帧，换胎片 5 分钟、雨刮片 3 分钟。

## 注意

- **脚本里写死了 `E:/auto/blender` 绝对路径**（`lib_base.py` 的 `BL` 常量、各脚本的输出路径）。换机器或换目录时改这一处，并同步 `encode*.py` 里的 `SRC` / `OUT`。
- 字幕用的是系统字体 `C:/Windows/Fonts/simhei.ttf`（黑体）和 `bahnschrift.ttf`，非 Windows 环境需要换成有中文的字体。
- `.blend` 已内嵌所有网格，不依赖外部模型；但文字对象的字体是外部引用。
- 两条片子的时间线在 `lib_base.py` 顶部：`P1`–`P7` 帧区间、`LIFT` 顶升高度、`JACK_UP0` 等常量，改节奏从这里入手。

## 模型授权

`models/ferrari.glb` 来自 `three.js` 示例库，仅作技术演示，**未确认商用授权**。正式对外发布前请替换为授权明确的家用车模型——替换后需按新车的轮心坐标、螺栓圆直径调整 `build3.py` 里的 `W`、`NUT_C`、`JACK` 等参数。
