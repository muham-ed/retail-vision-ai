import cv2
import numpy as np
import os

def create_correct_counting_line_image(output_path):
    width, height = 1280, 720
    # Deep professional dark blue/slate canvas
    img = np.full((height, width, 3), (24, 15, 10), dtype=np.uint8)

    # Grid overlay background for technical look
    for x in range(0, width, 40):
        cv2.line(img, (x, 0), (x, height), (35, 25, 18), 1)
    for y in range(0, height, 40):
        cv2.line(img, (0, y), (width, y), (35, 25, 18), 1)

    # 1. ENTRANCE LINE (IN/OUT LINE) - At Store Main Entrance (Bottom)
    line_start = (200, 620)
    line_end = (1080, 620)
    cv2.line(img, line_start, line_end, (255, 255, 255), 4)

    # IN / OUT Direction Arrows
    # IN (Arrow Pointing UP - Into Store)
    cv2.arrowedLine(img, (400, 670), (400, 570), (50, 220, 50), 3, tipLength=0.3)
    cv2.putText(img, "IN", (385, 695), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (50, 220, 50), 2)

    # OUT (Arrow Pointing DOWN - Leaving Store)
    cv2.arrowedLine(img, (880, 570), (880, 670), (50, 100, 255), 3, tipLength=0.3)
    cv2.putText(img, "OUT", (860, 695), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (50, 100, 255), 2)

    # Label on Line
    cv2.rectangle(img, (520, 600), (760, 640), (40, 30, 20), -1)
    cv2.rectangle(img, (520, 600), (760, 640), (255, 255, 255), 1)
    cv2.putText(img, "MAIN ENTRANCE LINE", (530, 627), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)

    # 2. SHELF A ZONE (DWELL TIME ANALYTICS) - Top Left
    shelf_poly = np.array([[80, 120], [480, 120], [480, 440], [80, 440]], np.int32)
    overlay = img.copy()
    cv2.fillPoly(overlay, [shelf_poly], (255, 120, 0)) # Semi-transparent Cyan/Blue fill
    cv2.addWeighted(overlay, 0.15, img, 0.85, 0, img)
    cv2.polylines(img, [shelf_poly], True, (255, 180, 0), 2)

    cv2.rectangle(img, (90, 130), (330, 170), (40, 30, 20), -1)
    cv2.putText(img, "SHELF A (DWELL ZONE)", (100, 157), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 180, 0), 2)
    cv2.putText(img, "• Tracks >3s Product Interest", (100, 210), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1)
    cv2.putText(img, "• Zero Line-Crossing Interference", (100, 240), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1)

    # 3. CASHIER QUEUE ZONE (QUEUE ANALYTICS) - Top Right
    queue_poly = np.array([[800, 120], [1200, 120], [1200, 440], [800, 440]], np.int32)
    overlay = img.copy()
    cv2.fillPoly(overlay, [queue_poly], (50, 50, 255)) # Red tint for queue alert zone
    cv2.addWeighted(overlay, 0.15, img, 0.85, 0, img)
    cv2.polylines(img, [queue_poly], True, (80, 80, 255), 2)

    cv2.rectangle(img, (810, 130), (1070, 170), (40, 30, 20), -1)
    cv2.putText(img, "CASHIER QUEUE ZONE", (820, 157), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (80, 80, 255), 2)
    cv2.putText(img, "• Queue Length Monitor", (820, 210), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1)
    cv2.putText(img, "• Wait Time & Absence Alerts", (820, 240), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1)

    # Header / Title Bar
    cv2.rectangle(img, (0, 0), (width, 60), (30, 20, 15), -1)
    cv2.putText(img, "Retail Vision AI — Camera Calibration & Zone Isolation Architecture", (30, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.85, (56, 189, 248), 2)

    # Status / Architecture Badge
    cv2.rectangle(img, (30, 520), (500, 570), (20, 35, 20), -1)
    cv2.rectangle(img, (30, 520), (500, 570), (50, 200, 50), 1)
    cv2.putText(img, "STATUS: ARCHITECTURE VERIFIED [PASS]", (45, 552), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (50, 220, 50), 2)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    cv2.imwrite(output_path, img)
    print(f"Successfully created corrected architecture diagram at: {output_path}")

if __name__ == "__main__":
    out = r"C:\xampp\htdocs\برنامج_Python_لتحليل_تسجيلات_كاميرات\فيديوالعميل\counting-line.png"
    create_correct_counting_line_image(out)
