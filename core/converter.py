"""
格式转换模块
"""
import os
import subprocess
import re

class VideoConverter:
    """视频转换器类"""

    def __init__(self, ffmpeg_path="ffmpeg"):
        self.ffmpeg_path = ffmpeg_path

    def convert_video(self, input_path, output_path, output_format=None,
                     quality=23, progress_callback=None):
        """转换视频格式"""
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"输入文件不存在: {input_path}")

        if output_format is None:
            output_format = os.path.splitext(output_path)[1][1:]

        cmd = [
            self.ffmpeg_path,
            "-i", input_path,
            "-c:v", "libx264",
            "-crf", str(quality),
            "-preset", "medium",
            "-c:a", "aac",
            "-b:a", "128k",
            "-y",
            output_path
        ]

        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )

            # 简单进度回调
            if progress_callback:
                progress_callback(0)

            process.wait()

            if progress_callback:
                progress_callback(100)

            if process.returncode == 0:
                return True
            else:
                raise Exception(f"转换失败: {process.stderr.read()}")

        except subprocess.CalledProcessError as e:
            raise Exception(f"转换过程错误: {e}")

    def convert_audio(self, input_path, output_path, output_format="mp3",
                     bitrate="192k"):
        """转换音频格式"""
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"输入文件不存在: {input_path}")

        cmd = [
            self.ffmpeg_path,
            "-i", input_path,
            "-b:a", bitrate,
            "-y",
            output_path
        ]

        try:
            subprocess.run(cmd, check=True, capture_output=True)
            return True
        except subprocess.CalledProcessError as e:
            raise Exception(f"音频转换失败: {e}")

    def get_video_info(self, file_path):
        """获取视频信息"""
        cmd = [
            self.ffmpeg_path,
            "-i", file_path
        ]

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                stderr=subprocess.STDOUT
            )

            info = {}
            output = result.stderr

            # 解析时长
            duration_match = re.search(r"Duration: (\d{2}):(\d{2}):(\d{2}\.\d+)", output)
            if duration_match:
                hours, minutes, seconds = duration_match.groups()
                info["duration"] = int(hours) * 3600 + int(minutes) * 60 + float(seconds)

            # 解析分辨率
            resolution_match = re.search(r"(\d+)x(\d+)", output)
            if resolution_match:
                info["resolution"] = f"{resolution_match.group(1)}x{resolution_match.group(2)}"

            # 解析帧率
            fps_match = re.search(r"(\d+(?:\.\d+)?) fps", output)
            if fps_match:
                info["fps"] = float(fps_match.group(1))

            # 解析比特率
            bitrate_match = re.search(r"bitrate: (\d+) kb/s", output)
            if bitrate_match:
                info["bitrate"] = int(bitrate_match.group(1))

            return info

        except Exception as e:
            print(f"获取视频信息失败: {e}")
            return None

    def compress_video(self, input_path, output_path, target_size_mb=10):
        """压缩视频到指定大小"""
        info = self.get_video_info(input_path)
        if not info or "duration" not in info:
            raise Exception("无法获取视频信息")

        duration = info["duration"]
        target_bitrate = (target_size_mb * 8192) / duration

        cmd = [
            self.ffmpeg_path,
            "-i", input_path,
            "-c:v", "libx264",
            "-b:v", f"{target_bitrate:.0f}k",
            "-c:a", "aac",
            "-b:a", "128k",
            "-y",
            output_path
        ]

        try:
            subprocess.run(cmd, check=True, capture_output=True)
            return True
        except subprocess.CalledProcessError as e:
            raise Exception(f"压缩失败: {e}")