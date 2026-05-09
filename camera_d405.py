import pyrealsense2 as rs
import numpy as np
import cv2
import os

# ===================== 文件夹与自动编号配置 =====================
save_folder = "photos"
if not os.path.exists(save_folder):
    os.makedirs(save_folder)
    print(f"已自动创建保存目录: {save_folder}")

img_counter = 0

# ===================== D405 官方标准配置 =====================
pipeline = rs.pipeline()
config = rs.config()

# D405 推荐分辨率（官方最优）：彩色1280x720，深度1280x720 30fps
config.enable_stream(rs.stream.color, 1280, 720, rs.format.bgr8, 30)
config.enable_stream(rs.stream.depth, 1280, 720, rs.format.z16, 30)

# 启动相机
pipeline.start(config)

try:
    print("相机已启动，按 q 退出，按 s 保存图片")
    while True:
        # 等待获取一帧数据
        frames = pipeline.wait_for_frames()
        depth_frame = frames.get_depth_frame()
        color_frame = frames.get_color_frame()
        if not depth_frame or not color_frame:
            continue

        # 转换为numpy数组
        depth_image = np.asanyarray(depth_frame.get_data())
        color_image = np.asanyarray(color_frame.get_data())

        # 深度图着色
        depth_colormap = cv2.applyColorMap(cv2.convertScaleAbs(depth_image, alpha=0.03), cv2.COLORMAP_JET)

        # 拼接图像显示
        images = np.hstack((color_image, depth_colormap))
        
        # ======= 修改的自适应窗口部分 =======
        cv2.namedWindow('D405 实时画面', cv2.WINDOW_NORMAL)
        cv2.resizeWindow('D405 实时画面', 1280, 360)  # 设定初始窗口为原来一半大小
        cv2.imshow('D405 实时画面', images)

        # 按键操作
        key = cv2.waitKey(1)
        if key == ord('q'):
            break
        if key == ord('s'):
            color_filename = os.path.join(save_folder, f"d405_color_{img_counter:04d}.jpg")
            depth_filename = os.path.join(save_folder, f"d405_depth_{img_counter:04d}.png")
            
            cv2.imwrite(color_filename, color_image)
            cv2.imwrite(depth_filename, depth_image)
            
            print(f"图片已保存: 第 {img_counter} 组 -> {save_folder} 文件夹内")
            img_counter += 1

finally:
    pipeline.stop()
    cv2.destroyAllWindows()