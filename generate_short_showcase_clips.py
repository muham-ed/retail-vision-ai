"""
RetailVisionAI — Short Feature Showcase Videos Generator (WhatsApp & Client Ready)
Generates 3 short (15-second) commercial showcase videos:
  1. RetailVisionAI_01_Employee_Absence_Alert.mp4
  2. RetailVisionAI_02_Shelf_Engagement_Analytics.mp4
  3. RetailVisionAI_03_Heatmap_Hot_Dead_Zones.mp4
"""

import os
import subprocess
import cv2
import numpy as np
import imageio_ffmpeg


def load_frames(path: str, size=(1280, 720)) -> list[np.ndarray]:
    if not os.path.exists(path):
        # Fallback synthetic frames
        frames = []
        for _ in range(100):
            img = np.zeros((720, 1280, 3), dtype=np.uint8)
            img[:] = (30, 35, 45)
            frames.append(img)
        return frames

    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        raise FileNotFoundError(f"Could not open video: {path}")
    frames = []
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frames.append(cv2.resize(frame, size))
    cap.release()
    return frames


def draw_hud_banner(img: np.ndarray, tag: str, title: str, subtitle: str, accent_bgr=(216, 78, 29), alert=False) -> np.ndarray:
    out = img.copy()
    h, w = out.shape[:2]

    # Top dark translucent bar
    overlay = out.copy()
    bar_color = (25, 25, 185) if alert else (25, 20, 15)
    cv2.rectangle(overlay, (0, 0), (w, 86), bar_color, -1)
    cv2.addWeighted(overlay, 0.82, out, 0.18, 0, out)

    # Bottom accent line
    cv2.line(out, (0, 86), (w, 86), accent_bgr, 3)

    # Tag badge
    badge_color = (30, 30, 220) if alert else accent_bgr
    cv2.rectangle(out, (20, 16), (280, 68), badge_color, -1)
    cv2.putText(out, tag, (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.68, (255, 255, 255), 2, cv2.LINE_AA)

    # Title & Subtitle
    cv2.putText(out, title, (300, 42), cv2.FONT_HERSHEY_SIMPLEX, 0.80, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(out, subtitle, (300, 72), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (220, 235, 255), 1, cv2.LINE_AA)

    # Watermark
    cv2.rectangle(out, (20, h - 48), (440, h - 14), (15, 15, 15), -1)
    cv2.putText(out, "Retail Vision AI | 100% Offline - Zero Face ID", (32, h - 24), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (255, 255, 255), 1, cv2.LINE_AA)
    return out


def encode_video(temp_avi: str, final_mp4: str):
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ff, "-y",
        "-i", temp_avi,
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        "-crf", "24",
        final_mp4,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg encoding failed: {res.stderr[-500:]}")
    if os.path.exists(temp_avi):
        os.remove(temp_avi)


def generate_clip_01_employee_absence(frames: list[np.ndarray], output_path: str):
    """Clip 1: Employee Absence Alert (15s = 375 frames)."""
    W, H = 1280, 720
    fps = 25.0
    n = len(frames)
    temp_avi = output_path.replace(".mp4", "_temp.avi")
    writer = cv2.VideoWriter(temp_avi, cv2.VideoWriter_fourcc(*"MJPG"), fps, (W, H))

    zone_pts = np.array([[850, 150], [1220, 150], [1220, 480], [850, 480]], dtype=np.int32)

    for i in range(375):
        f = frames[i % n].copy()
        is_absent = (i >= 125)  # absent after 5 seconds

        zone_color = (0, 0, 255) if is_absent else (0, 220, 100)
        overlay = f.copy()
        cv2.fillPoly(overlay, [zone_pts], zone_color)
        cv2.addWeighted(overlay, 0.25 if is_absent else 0.12, f, 0.75 if is_absent else 0.88, 0, f)
        cv2.polylines(f, [zone_pts], True, zone_color, 4)

        status_txt = "ABSENT (>3 MIN)" if is_absent else "STAFF PRESENT [OK]"
        cv2.rectangle(f, (850, 100), (1220, 150), zone_color, -1)
        cv2.putText(f, f"CASHIER 1: {status_txt}", (860, 135), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (255, 255, 255), 2, cv2.LINE_AA)

        if is_absent and (i // 8) % 2 == 0:
            cv2.rectangle(f, (220, 560), (1060, 640), (0, 0, 220), -1)
            cv2.rectangle(f, (220, 560), (1060, 640), (255, 255, 255), 2)
            cv2.putText(f, "🚨 ALERT: CASHIER DESK VACANT! NOTIFICATION SENT TO MANAGER",
                        (240, 610), cv2.FONT_HERSHEY_SIMPLEX, 0.68, (255, 255, 255), 2, cv2.LINE_AA)

        out_frame = draw_hud_banner(
            f,
            "FEATURE 01/03",
            "Employee Absence Alert / مراقبة غياب الموظف",
            "Instant alert sent to manager when service counter is vacant > 3 minutes",
            accent_bgr=(0, 0, 255) if is_absent else (0, 220, 100),
            alert=is_absent
        )
        writer.write(out_frame)

    writer.release()
    encode_video(temp_avi, output_path)
    print(f"Generated Clip 01 at: {output_path}")


def generate_clip_02_shelf_engagement(frames: list[np.ndarray], output_path: str):
    """Clip 2: Shelf Engagement & Stoppage > 3s (15s = 375 frames)."""
    W, H = 1280, 720
    fps = 25.0
    n = len(frames)
    temp_avi = output_path.replace(".mp4", "_temp.avi")
    writer = cv2.VideoWriter(temp_avi, cv2.VideoWriter_fourcc(*"MJPG"), fps, (W, H))

    shelf_pts = np.array([[100, 200], [450, 200], [450, 580], [100, 580]], dtype=np.int32)

    for i in range(375):
        f = frames[i % n].copy()
        dwell_sec = round(min(12.5, i / 25.0), 1)
        is_engaged = dwell_sec >= 3.0

        zone_color = (0, 215, 255) if is_engaged else (200, 200, 200)
        overlay = f.copy()
        cv2.fillPoly(overlay, [shelf_pts], zone_color)
        cv2.addWeighted(overlay, 0.18, f, 0.82, 0, f)
        cv2.polylines(f, [shelf_pts], True, zone_color, 3)

        cv2.rectangle(f, (100, 150), (450, 200), (30, 30, 30), -1)
        cv2.putText(f, f"PROMO SHELF 04 | STOP: {dwell_sec}s", (110, 185), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (255, 255, 255), 2, cv2.LINE_AA)

        if is_engaged:
            cv2.rectangle(f, (100, 590), (450, 630), (0, 180, 0), -1)
            cv2.putText(f, "HIGH ENGAGEMENT DETECTED (>3s)", (110, 618), cv2.FONT_HERSHEY_SIMPLEX, 0.58, (255, 255, 255), 2, cv2.LINE_AA)

        out_frame = draw_hud_banner(
            f,
            "FEATURE 02/03",
            "Shelf Engagement Analytics / قياس جاذبية الرفوف",
            "Measures customer dwell time in front of promo displays (>3s threshold)",
            accent_bgr=(0, 215, 255)
        )
        writer.write(out_frame)

    writer.release()
    encode_video(temp_avi, output_path)
    print(f"Generated Clip 02 at: {output_path}")


def generate_clip_03_heatmap(frames: list[np.ndarray], output_path: str):
    """Clip 3: Animated Heatmap Hot vs Dead Zones (15s = 375 frames)."""
    W, H = 1280, 720
    fps = 25.0
    n = len(frames)
    temp_avi = output_path.replace(".mp4", "_temp.avi")
    writer = cv2.VideoWriter(temp_avi, cv2.VideoWriter_fourcc(*"MJPG"), fps, (W, H))

    heat_map = np.zeros((H, W), dtype=np.float32)
    rng = np.random.default_rng(42)
    for cx, cy, sx, sy, n_pts in [(640, 380, 170, 95, 4000), (360, 440, 90, 80, 3000), (960, 420, 85, 85, 3200)]:
        xs = np.clip(rng.normal(cx, sx, n_pts).astype(int), 0, W - 1)
        ys = np.clip(rng.normal(cy, sy, n_pts).astype(int), 0, H - 1)
        np.add.at(heat_map, (ys, xs), 1.0)

    heat_norm = np.clip(heat_map / heat_map.max() * 255.0, 0, 255).astype(np.uint8)
    heat_blur = cv2.GaussianBlur(heat_norm, (71, 71), 0)
    heat_color = cv2.applyColorMap(heat_blur, cv2.COLORMAP_JET)

    for i in range(375):
        base = frames[(i + 50) % n].copy()
        alpha = min(0.55, 0.10 + (i / 150.0) * 0.45)
        blended = cv2.addWeighted(base, 1.0 - alpha, heat_color, alpha, 0)

        # Callouts
        cv2.rectangle(blended, (240, 350), (500, 520), (0, 255, 255), 2)
        cv2.putText(blended, "HOT ZONE (68% Traffic)", (248, 340), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 255), 2, cv2.LINE_AA)

        cv2.rectangle(blended, (50, 130), (270, 260), (255, 200, 100), 2)
        cv2.putText(blended, "DEAD ZONE (4% Traffic)", (55, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (255, 220, 150), 2, cv2.LINE_AA)

        out_frame = draw_hud_banner(
            blended,
            "FEATURE 03/03",
            "Spatial Heatmap & Dead Zone Analysis / الخريطة الحرارية",
            "Pinpoints high-footfall hot zones and low-engagement dead zones",
            accent_bgr=(0, 140, 255)
        )
        writer.write(out_frame)

    writer.release()
    encode_video(temp_avi, output_path)
    print(f"Generated Clip 03 at: {output_path}")


def main():
    os.makedirs("outputs", exist_ok=True)
    raw_path = os.path.join("فيديوالعميل", "people-walking (1).mp4")
    frames = load_frames(raw_path)

    generate_clip_01_employee_absence(frames, os.path.join("outputs", "RetailVisionAI_01_Employee_Absence_Alert.mp4"))
    generate_clip_02_shelf_engagement(frames, os.path.join("outputs", "RetailVisionAI_02_Shelf_Engagement_Analytics.mp4"))
    generate_clip_03_heatmap(frames, os.path.join("outputs", "RetailVisionAI_03_Heatmap_Hot_Dead_Zones.mp4"))
    print("ALL 3 SHORT SHOWCASE CLIPS GENERATED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
