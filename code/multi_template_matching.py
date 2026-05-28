import os
import cv2
import numpy as np
import json
from nms import non_max_suppression_fast
from pyramid_scaling import pyramid_scaling_match
from preprocessing import preprocess_image

def rotate_image(image, angle):
    # [GIỮ NGUYÊN CODE CỦA BẠN]
    if angle == 0: return image
    (h, w) = image.shape[:2]
    center = (w // 2, h // 2)
    M = cv2.getRotationMatrix2D(center, angle, 1.0)
    cos, sin = np.abs(M[0, 0]), np.abs(M[0, 1])
    nW, nH = int((h * sin) + (w * cos)), int((h * cos) + (w * sin))
    M[0, 2] += (nW / 2) - center[0]
    M[1, 2] += (nH / 2) - center[1]
    return cv2.warpAffine(image, M, (nW, nH))

def multi_template_matching(image_path, templates_config, output_path):
    """
    templates_config: Một dictionary chứa thông tin các template cần tìm.
    """
    # 1. Đọc ảnh gốc
    img_rgb = cv2.imread(image_path)
    if img_rgb is None:
        print("[LỖI] Không thể đọc ảnh gốc.")
        return

    # Tiền xử lý ảnh: Lọc mờ nhiễu bằng Bilateral Filter
    processed_rgb = preprocess_image(img_rgb)

    img_gray = cv2.cvtColor(processed_rgb, cv2.COLOR_BGR2GRAY)
    output_img = img_rgb.copy()

    scale_start = float(os.getenv("SCALE_START"))
    scale_end = float(os.getenv("SCALE_END"))
    scale_steps = int(os.getenv("SCALE_STEPS"))
    overlap_thresh = float(os.getenv("OVERLAP_THRESH"))
    global_threshold = float(os.getenv("MATCH_THRESHOLD"))

    # Đọc angles từ biến môi trường
    angles_str = os.getenv("ANGLES", "0,90,180,270")
    angles = [int(a.strip()) for a in angles_str.split(",")]

    detection_results = []

    # 2. Duyệt qua từng loại linh kiện (template) trong config
    for component_name, config in templates_config.items():
        template_path = config["path"]
        threshold = global_threshold
        color = config["color"]

        base_template = cv2.imread(template_path, 0)
        if base_template is None:
            print(f"[CẢNH BÁO] Không tìm thấy template cho {component_name} tại {template_path}. Bỏ qua.")
            continue

        all_boxes = []

        print(f"[*] Đang quét linh kiện: {component_name} (Threshold: {threshold})...")

        # 3. Quét góc và Scale cho linh kiện hiện tại
        for angle in angles:
            template = rotate_image(base_template, angle)
            boxes = pyramid_scaling_match(
                img_gray, template, threshold, scale_start, scale_end, scale_steps
            )
            all_boxes.extend(boxes)

        # 4. Áp dụng NMS riêng cho từng loại linh kiện
        pick = []
        if len(all_boxes) > 0:
            all_boxes_np = np.array(all_boxes)
            pick = non_max_suppression_fast(all_boxes_np, overlapThresh=overlap_thresh)

        # 5. Vẽ kết quả của linh kiện này lên ảnh output tổng
        if len(pick) > 0:
            print(f"   -> Tìm thấy {len(pick)} {component_name}.")
            for box in pick:
                startX, startY, endX, endY, score = box
                startX, startY, endX, endY = int(startX), int(startY), int(endX), int(endY)

                # Thêm thông tin bounding box vào kết quả JSON
                detection_results.append({
                    "component": component_name,
                    "bbox": [startX, startY, endX, endY],
                    "score": float(score)
                })

                # Vẽ Box với màu đặc trưng
                cv2.rectangle(output_img, (startX, startY), (endX, endY), color, 2)

                # Viết Tên linh kiện + Score
                text = f"{component_name}: {score:.2f}"
                y_text = startY - 10 if startY - 10 > 10 else startY + 20
                cv2.putText(output_img, text, (startX, y_text), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        else:
            print(f"   -> Không tìm thấy {component_name} nào.")

    # Đảm bảo thư mục output tồn tại
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # 6. Lưu ảnh output cuối cùng (đã chứa tất cả linh kiện)
    cv2.imwrite(output_path, output_img)
    print(f"\n[INFO] Đã lưu kết quả ảnh tại: {output_path}")

    # 7. In và lưu file JSON
    output_json_path = os.path.splitext(output_path)[0] + ".json"
    json_data = json.dumps(detection_results, indent=4, ensure_ascii=False)
    with open(output_json_path, "w", encoding="utf-8") as f:
        f.write(json_data)
        
    print(f"[INFO] Đã lưu kết quả JSON tại: {output_json_path}")
    print("\n--- JSON OUTPUT ---")
    print(json_data)
    print("-------------------\n")

    return detection_results
