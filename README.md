# D405 对齐拍照程序

本项目用于使用 Intel RealSense D405 相机采集彩色图和深度图。程序会先将深度图对齐到彩色图坐标系，然后再进行预览、滤波和保存。

## 项目环境

硬件要求：

- Intel RealSense D405 相机
- 推荐使用 USB 3.0 接口

软件要求：

- Python 3.8 或更高版本
- Intel RealSense SDK 2.0 / RealSense Runtime
- Python 依赖库：

```bash
pip install pyrealsense2 numpy opencv-python
```

依赖说明：

- `pyrealsense2`：用于访问 RealSense 相机、配置彩色/深度流、深度对齐和彩色对齐、Temporal Filter。
- `numpy`：用于图像数组转换和深度图中值滤波。
- `opencv-python`：用于实时显示、按键控制、深度图伪彩色显示和图片保存。

## 主程序

运行：

```bash
python camera_d405.py
```

按键说明：

- `s`：采集并保存一组图片。
- `q`：退出程序。

## 工作流

`camera_d405.py` 的运行流程如下：

1. 如果不存在 `photos/` 文件夹，则自动创建。
2. 配置 D405 彩色流和深度流：

```text
color: 1280 x 720, BGR8, 30 FPS
depth: 1280 x 720, Z16, 30 FPS
```

3. 创建深度到彩色的对齐对象：

```python
align = rs.align(rs.stream.color)
```

4. 启动 RealSense pipeline。
5. 程序启动后先读取一帧数据，将深度图对齐到彩色图，然后读取一次对齐后的相机内参。
6. 将对齐后的内参保存到：

```text
photos/d405_aligned_intrinsics.json
```

7. 进入实时预览循环。
8. 每一帧都会执行：

- 等待新的 frameset
- 将深度图对齐到彩色图
- 将彩色帧和深度帧转换为 NumPy 数组
- 左右并排显示彩色图和深度伪彩色图

9. 按下 `s` 后执行一次采集：

- 重置 Temporal Filter
- 预热 `30` 帧
- 采集 `10` 帧对齐后的深度图
- 采集过程中应用 Temporal Filter
- 对 `10` 帧深度图计算中值，得到最终深度图
- 保存彩色图和对齐后的中值深度图

保存的图片示例：

```text
photos/d405_color_0000.jpg
photos/d405_depth_0000.png
```

其中 `d405_depth_*.png` 是 16 位深度 PNG。深度值是 RealSense 的原始深度单位，如果需要转换为米，需要乘以内参文件中的 `depth_scale_m_per_unit`：

```python
depth_meters = depth_value * depth_scale_m_per_unit
```

`depth_scale_m_per_unit` 保存在：

```text
photos/d405_aligned_intrinsics.json
```

## 输出文件

运行过程中生成的文件会保存在 `photos/` 文件夹中：

- `d405_color_XXXX.jpg`：采集的彩色图。
- `d405_depth_XXXX.png`：对齐到彩色图后的中值深度图。
- `d405_aligned_intrinsics.json`：对齐后的深度内参、彩色内参和深度缩放系数。

## Git 忽略文件

以下生成文件和缓存目录不会提交到 Git：

- `photos/`
- `re_pic/`
- `__pycache__/`
- `*.py[cod]`
