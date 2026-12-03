import os
import subprocess
import imageio_ffmpeg

def convert_mp4_to_h264(input_path, output_path):
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg_exe, "-y",
        "-i", input_path,
        "-vcodec", "libx264",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        output_path
    ]
    print(f"Converting {input_path} -> {output_path} with libx264...")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode == 0 and os.path.exists(output_path):
        print(f"✅ Conversion successful! Web-compatible H.264 video saved at: {output_path}")
    else:
        print("❌ Conversion failed:", result.stderr)

if __name__ == "__main__":
    src = r"C:\xampp/htdocs\برنامج_Python_لتحليل_تسجيلات_كاميرات\فيديوالعميل\output_video.mp4"
    dest = r"C:\xampp/htdocs\برنامج_Python_لتحليل_تسجيلات_كاميرات\فيديوالعميل\output_video_h264.mp4"
    convert_mp4_to_h264(src, dest)
