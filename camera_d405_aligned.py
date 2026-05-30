import argparse
import json
from pathlib import Path
from time import strftime

import cv2
import numpy as np
import pyrealsense2 as rs


def intrinsics_to_dict(intrinsics):
    return {
        "width": intrinsics.width,
        "height": intrinsics.height,
        "ppx": intrinsics.ppx,
        "ppy": intrinsics.ppy,
        "fx": intrinsics.fx,
        "fy": intrinsics.fy,
        "model": str(intrinsics.model),
        "coeffs": list(intrinsics.coeffs),
    }


def save_aligned_capture(output_dir, width, height, fps, warmup_frames):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    pipeline = rs.pipeline()
    config = rs.config()
    config.enable_stream(rs.stream.depth, width, height, rs.format.z16, fps)
    config.enable_stream(rs.stream.color, width, height, rs.format.bgr8, fps)

    align = rs.align(rs.stream.color)

    profile = pipeline.start(config)
    try:
        depth_sensor = profile.get_device().first_depth_sensor()
        depth_scale = depth_sensor.get_depth_scale()

        aligned_frames = None
        for _ in range(max(1, warmup_frames)):
            frames = pipeline.wait_for_frames()
            aligned_frames = align.process(frames)

        aligned_depth_frame = aligned_frames.get_depth_frame()
        color_frame = aligned_frames.get_color_frame()
        if not aligned_depth_frame or not color_frame:
            raise RuntimeError("Failed to get aligned depth/color frames from D405.")

        color_image = np.asanyarray(color_frame.get_data())
        aligned_depth_image = np.asanyarray(aligned_depth_frame.get_data())
        depth_colormap = cv2.applyColorMap(
            cv2.convertScaleAbs(aligned_depth_image, alpha=0.03),
            cv2.COLORMAP_JET,
        )

        stamp = strftime("%Y%m%d_%H%M%S")
        color_path = output_dir / f"d405_color_{stamp}.png"
        depth_path = output_dir / f"d405_aligned_depth_{stamp}.png"
        depth_vis_path = output_dir / f"d405_aligned_depth_vis_{stamp}.png"
        intrinsics_path = output_dir / f"d405_aligned_intrinsics_{stamp}.json"

        cv2.imwrite(str(color_path), color_image)
        cv2.imwrite(str(depth_path), aligned_depth_image)
        cv2.imwrite(str(depth_vis_path), depth_colormap)

        aligned_depth_intrinsics = (
            aligned_depth_frame.profile.as_video_stream_profile().intrinsics
        )
        color_intrinsics = color_frame.profile.as_video_stream_profile().intrinsics
        intrinsics_data = {
            "depth_scale_m_per_unit": depth_scale,
            "aligned_to": "color",
            "aligned_depth_intrinsics": intrinsics_to_dict(aligned_depth_intrinsics),
            "color_intrinsics": intrinsics_to_dict(color_intrinsics),
            "files": {
                "color": color_path.name,
                "aligned_depth": depth_path.name,
                "aligned_depth_visualization": depth_vis_path.name,
            },
        }
        intrinsics_path.write_text(
            json.dumps(intrinsics_data, indent=2),
            encoding="utf-8",
        )

        return color_path, depth_path, depth_vis_path, intrinsics_path
    finally:
        pipeline.stop()


def main():
    parser = argparse.ArgumentParser(description="Capture aligned D405 color/depth images.")
    parser.add_argument("--output", default="captures", help="Directory for saved images.")
    parser.add_argument("--width", type=int, default=640)
    parser.add_argument("--height", type=int, default=480)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument(
        "--warmup-frames",
        type=int,
        default=30,
        help="Frames to skip before saving so exposure/depth can settle.",
    )
    args = parser.parse_args()

    paths = save_aligned_capture(
        output_dir=args.output,
        width=args.width,
        height=args.height,
        fps=args.fps,
        warmup_frames=args.warmup_frames,
    )
    print("Saved:")
    for path in paths:
        print(f"  {path}")


if __name__ == "__main__":
    main()
