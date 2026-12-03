"""
Retail Vision AI - Unified 4-Stage Commercial Demo Video Generator (WhatsApp & Pitch Ready)
Matches the 4 stages of the Demo Script:
  1. Existing CCTV Feed (RTSP / Zero New Hardware)
  2. Live RF-DETR + ByteTrack Footfall Line Counter (IN / OUT)
  3. Cashier Queue Bottleneck Alert (Turns RED at Queue = 7 -> "OPEN EXTRA CASHIER")
  4. Spatial Heatmap Overlay (Hot Zones vs Dead Zones)

Outputs: outputs/RetailVisionAI_Full_Demo_WhatsApp.mp4 (H.264, 720p, <12MB)
"""

import os
import subprocess
import cv2
import numpy as np
import imageio_ffmpeg


def load_frames(path: str, size=(1280, 720)) -> list[np.ndarray]:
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


def draw_hud_banner(img: np.ndarray, stage_tag: str, title: str, subtitle: str, accent_bgr=(216, 78, 29), alert=False) -> np.ndarray:
    out = img.copy()
    h, w = out.shape[:2]

    # Top dark translucent bar
    overlay = out.copy()
    bar_color = (25, 25, 185) if alert else (25, 20, 15)
    cv2.rectangle(overlay, (0, 0), (w, 86), bar_color, -1)
    cv2.addWeighted(overlay, 0.82, out, 0.18, 0, out)

    # Bottom accent line
    cv2.line(out, (0, 86), (w, 86), accent_bgr, 3)

    # Stage badge on left
    badge_color = (30, 30, 220) if alert else accent_bgr
    cv2.rectangle(out, (20, 16), (255, 68), badge_color, -1)
    cv2.putText(out, stage_tag, (34, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (255, 255, 255), 2, cv2.LINE_AA)

    # Title & subtitle
    cv2.putText(out, title, (275, 42), cv2.FONT_HERSHEY_SIMPLEX, 0.82, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(out, subtitle, (275, 72), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (220, 235, 255), 1, cv2.LINE_AA)

    # Brand watermark bottom-left
    cv2.rectangle(out, (20, h - 48), (440, h - 14), (15, 15, 15), -1)
    cv2.putText(out, "Retail Vision AI | 100% Offline - Zero Face ID", (32, h - 24), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (255, 255, 255), 1, cv2.LINE_AA)
    return out


def main():
    raw_path = os.path.join("فيديوالعميل", "people-walking (1).mp4")
    clean_path = os.path.join("outputs", "people-walking (1)_clean_output.mp4")

    if not os.path.exists(clean_path):
        clean_path = os.path.join("فيديوالعميل", "output_video.mp4")

    print("Loading source frames...")
    raw_frames = load_frames(raw_path)
    clean_frames = load_frames(clean_path)

    n_raw = len(raw_frames)
    n_clean = len(clean_frames)
    fps = 25.0
    W, H = 1280, 720

    os.makedirs("outputs", exist_ok=True)
    temp_avi = os.path.join("outputs", "_temp_full_demo.avi")
    final_mp4 = os.path.join("outputs", "RetailVisionAI_Full_Demo_WhatsApp.mp4")

    writer = cv2.VideoWriter(temp_avi, cv2.VideoWriter_fourcc(*"MJPG"), fps, (W, H))

    # --- STAGE 1: 0s - 7s (175 frames) -> Existing Raw CCTV Camera ---
    for i in range(175):
        f = raw_frames[i % n_raw].copy()
        # Subtle REC dot
        if (i // 12) % 2 == 0:
            cv2.circle(f, (W - 140, 120), 8, (0, 0, 255), -1)
        cv2.putText(f, "CAM-01 LIVE", (W - 125, 127), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2, cv2.LINE_AA)
        frame_out = draw_hud_banner(
            f,
            "STAGE 1 / 4",
            "Existing Store CCTV Feed (RTSP / ONVIF)",
            "Works on current Dahua / Hikvision cameras - $0 New Camera Cost",
            accent_bgr=(248, 189, 56),
        )
        writer.write(frame_out)

    # --- STAGE 2: 7s - 20s (325 frames) -> Live RF-DETR + ByteTrack + Line Counter ---
    for i in range(325):
        f = clean_frames[i % n_clean].copy()
        frame_out = draw_hud_banner(
            f,
            "STAGE 2 / 4",
            "Live AI Detection & Footfall Line Counter",
            "RF-DETR + ByteTrack tracking visitors IN / OUT without facial recognition",
            accent_bgr=(153, 211, 52),
        )
        writer.write(frame_out)

    # --- STAGE 3: 20s - 32s (300 frames) -> Cashier Queue Bottleneck Alert (Turns RED at 7) ---
    for i in range(300):
        f = clean_frames[(i + 60) % n_clean].copy()
        progress = i / 300.0
        if progress < 0.25:
            q_count = 3
            is_alert = False
        elif progress < 0.45:
            q_count = 5
            is_alert = False
        elif progress < 0.65:
            q_count = 6
            is_alert = True
        else:
            q_count = 7
            is_alert = True

        # Draw Cashier Queue Polygon Zone on right side of store floor
        zone_pts = np.array([[830, 220], [1230, 220], [1230, 620], [830, 620]], dtype=np.int32)
        zone_color = (0, 0, 255) if is_alert else (0, 200, 255)
        overlay = f.copy()
        cv2.fillPoly(overlay, [zone_pts], zone_color)
        cv2.addWeighted(overlay, 0.22 if is_alert else 0.14, f, 0.78 if is_alert else 0.86, 0, f)
        cv2.polylines(f, [zone_pts], True, zone_color, 4)

        # Zone Label Box
        cv2.rectangle(f, (830, 175), (1230, 220), zone_color, -1)
        q_label = f"CASHIER QUEUE: {q_count} PERSONS"
        cv2.putText(f, q_label, (845, 206), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (255, 255, 255), 2, cv2.LINE_AA)

        # Flash Alert Banner when queue >= 6
        if is_alert and ((i // 10) % 2 == 0 or q_count == 7):
            cv2.rectangle(f, (260, 560), (1020, 635), (0, 0, 210), -1)
            cv2.rectangle(f, (260, 560), (1020, 635), (255, 255, 255), 2)
            cv2.putText(
                f,
                f"ALERT: QUEUE = {q_count} (>4 min wait) -> OPEN EXTRA CASHIER!",
                (282, 608),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.72,
                (255, 255, 255),
                2,
                cv2.LINE_AA,
            )

        frame_out = draw_hud_banner(
            f,
            "STAGE 3 / 4",
            f"Cashier Queue Monitor (Queue = {q_count})" + (" - BOTTLENECK!" if is_alert else ""),
            "Instant alert when queue exceeds threshold to prevent lost sales",
            accent_bgr=(0, 0, 255) if is_alert else (36, 191, 251),
            alert=is_alert,
        )
        writer.write(frame_out)

    # --- STAGE 4: 32s - 44s (300 frames) -> Spatial Heatmap Overlay (Hot vs Dead Zones) ---
    heat_map = np.zeros((H, W), dtype=np.float32)
    rng = np.random.default_rng(7)
    # Hot zones along main walking corridor & left promotional shelf
    for cx, cy, sx, sy, n_pts in [
        (640, 380, 170, 95, 4500),
        (360, 440, 90, 80, 3200),
        (960, 420, 85, 85, 3600),
    ]:
        xs = np.clip(rng.normal(cx, sx, n_pts).astype(int), 0, W - 1)
        ys = np.clip(rng.normal(cy, sy, n_pts).astype(int), 0, H - 1)
        np.add.at(heat_map, (ys, xs), 1.0)

    heat_norm = np.clip(heat_map / heat_map.max() * 255.0, 0, 255).astype(np.uint8)
    heat_blur = cv2.GaussianBlur(heat_norm, (71, 71), 0)
    heat_color = cv2.applyColorMap(heat_blur, cv2.COLORMAP_JET)

    for i in range(300):
        base = clean_frames[(i + 120) % n_clean].copy()
        alpha = min(0.52, 0.15 + (i / 80.0) * 0.37)
        blended = cv2.addWeighted(base, 1.0 - alpha, heat_color, alpha, 0)

        # Hot & Dead Zone callouts
        cv2.rectangle(blended, (240, 350), (500, 520), (0, 255, 255), 2)
        cv2.putText(blended, "HOT ZONE (68% Traffic)", (248, 340), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 255), 2, cv2.LINE_AA)

        cv2.rectangle(blended, (50, 130), (270, 260), (255, 200, 100), 2)
        cv2.putText(blended, "DEAD ZONE (4% Traffic)", (55, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (255, 220, 150), 2, cv2.LINE_AA)

        frame_out = draw_hud_banner(
            blended,
            "STAGE 4 / 4",
            "Spatial Heatmap & Shelf Engagement Analytics",
            "Red = High Footfall Hot Zones | Blue = Dead Zones needing promo display",
            accent_bgr=(0, 140, 255),
        )
        writer.write(frame_out)

    writer.release()

    # Encode to WhatsApp-compatible H.264 MP4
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
    print("Encoding WhatsApp-ready H.264 MP4...")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg encoding failed: {res.stderr[-500:]}")

    if os.path.exists(temp_avi):
        os.remove(temp_avi)

    size_mb = os.path.getsize(final_mp4) / (1024 * 1024)
    print(f"SUCCESS: Generated unified 4-stage demo video at {final_mp4} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
