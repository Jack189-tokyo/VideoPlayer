"""
视频编辑器模块
"""
import os
import subprocess
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from datetime import datetime
import tempfile

class VideoEditor:
    """视频编辑器类"""

    def __init__(self, ffmpeg_path="ffmpeg"):
        self.ffmpeg_path = ffmpeg_path

    def capture_screenshot(self, video_path, output_path=None, time_seconds=0):
        """截图功能"""
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            video_name = os.path.splitext(os.path.basename(video_path))[0]
            output_path = f"{video_name}_screenshot_{timestamp}.jpg"

        # 使用OpenCV截图
        try:
            cap = cv2.VideoCapture(video_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            target_frame = int(time_seconds * fps)
            cap.set(cv2.CAP_PROP_POS_FRAMES, target_frame)

            ret, frame = cap.read()
            if ret:
                # 转换BGR到RGB
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(frame_rgb)
                img.save(output_path, quality=95)
                cap.release()
                return output_path

            cap.release()
            return None

        except Exception as e:
            print(f"截图失败: {e}")
            return None

    def extract_audio(self, video_path, output_path=None, audio_format="mp3"):
        """提取音频"""
        if output_path is None:
            video_name = os.path.splitext(os.path.basename(video_path))[0]
            output_path = f"{video_name}_audio.{audio_format}"

        cmd = [
            self.ffmpeg_path,
            "-i", video_path,
            "-vn",  # 禁用视频
            "-y",  # 覆盖输出文件
            output_path
        ]

        try:
            subprocess.run(cmd, check=True, capture_output=True)
            return output_path
        except subprocess.CalledProcessError as e:
            print(f"提取音频失败: {e}")
            return None

    def add_watermark(self, video_path, watermark_text, output_path=None,
                     position="bottom-right", opacity=0.7, font_size=30):
        """添加文字水印"""
        if output_path is None:
            video_name = os.path.splitext(os.path.basename(video_path))[0]
            output_path = f"{video_name}_watermarked.mp4"

        # 水印位置参数映射
        position_map = {
            "top-left": "10:10",
            "top-right": "main_w-text_w-10:10",
            "bottom-left": "10:main_h-text_h-10",
            "bottom-right": "main_w-text_w-10:main_h-text_h-10",
            "center": "(main_w-text_w)/2:(main_h-text_h)/2"
        }

        x_y = position_map.get(position, "main_w-text_w-10:main_h-text_h-10")

        # 构建FFmpeg命令
        cmd = [
            self.ffmpeg_path,
            "-i", video_path,
            "-vf", f"drawtext=text='{watermark_text}':"
                  f"fontcolor=white@0.{int(opacity*10)}:"
                  f"fontsize={font_size}:"
                  f"x={x_y}",
            "-codec:a", "copy",
            "-y",
            output_path
        ]

        try:
            subprocess.run(cmd, check=True, capture_output=True)
            return output_path
        except subprocess.CalledProcessError as e:
            print(f"添加水印失败: {e}")
            return None

    def trim_video(self, video_path, start_time, end_time, output_path=None):
        """裁剪视频"""
        if output_path is None:
            video_name = os.path.splitext(os.path.basename(video_path))[0]
            output_path = f"{video_name}_trimmed.mp4"

        duration = end_time - start_time

        cmd = [
            self.ffmpeg_path,
            "-i", video_path,
            "-ss", str(start_time),
            "-t", str(duration),
            "-c", "copy",
            "-avoid_negative_ts", "make_zero",
            "-y",
            output_path
        ]

        try:
            subprocess.run(cmd, check=True, capture_output=True)
            return output_path
        except subprocess.CalledProcessError as e:
            print(f"裁剪视频失败: {e}")
            return None

    def add_subtitle(self, video_path, subtitle_path, output_path=None):
        """添加字幕"""
        if output_path is None:
            video_name = os.path.splitext(os.path.basename(video_path))[0]
            output_path = f"{video_name}_subtitled.mp4"

        cmd = [
            self.ffmpeg_path,
            "-i", video_path,
            "-vf", f"subtitles={subtitle_path}",
            "-c:a", "copy",
            "-y",
            output_path
        ]

        try:
            subprocess.run(cmd, check=True, capture_output=True)
            return output_path
        except subprocess.CalledProcessError as e:
            print(f"添加字幕失败: {e}")
            return None

    def convert_format(self, video_path, output_path=None, format="mp4", quality=23):
        """转换视频格式"""
        if output_path is None:
            base_name = os.path.splitext(video_path)[0]
            output_path = f"{base_name}_converted.{format}"

        cmd = [
            self.ffmpeg_path,
            "-i", video_path,
            "-c:v", "libx264",
            "-crf", str(quality),
            "-c:a", "aac",
            "-b:a", "128k",
            "-y",
            output_path
        ]

        try:
            subprocess.run(cmd, check=True, capture_output=True)
            return output_path
        except subprocess.CalledProcessError as e:
            print(f"格式转换失败: {e}")
            return None

    def merge_videos(self, video_list, output_path=None):
        """合并多个视频"""
        if output_path is None:
            output_path = "merged_video.mp4"

        # 创建临时文件列表
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            temp_file = f.name
            for video in video_list:
                f.write(f"file '{os.path.abspath(video)}'\n")

        try:
            cmd = [
                self.ffmpeg_path,
                "-f", "concat",
                "-safe", "0",
                "-i", temp_file,
                "-c", "copy",
                "-y",
                output_path
            ]

            subprocess.run(cmd, check=True, capture_output=True)
            os.unlink(temp_file)
            return output_path
        except Exception as e:
            print(f"合并视频失败: {e}")
            if os.path.exists(temp_file):
                os.unlink(temp_file)
            return None