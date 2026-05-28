import os
from dotenv import load_dotenv
from multi_template_matching import multi_template_matching

load_dotenv()

# ================= CÁCH SỬ DỤNG =================
if __name__ == "__main__":
    IMAGE_PATH = "../drawings/1.png"
    OUTPUT_PATH = "./output/output_multi.png"

    # Định nghĩa danh sách các linh kiện cần tìm, mỗi loại một cấu hình riêng
    TEMPLATES_CONFIG = {
        "Capacitor": {
            "path": "../drawings/t11.png",
            "color": (0, 255, 0)  # Xanh lá
        },
        "Resistor": {
            "path": "../drawings/t12.png",
            "color": (255, 0, 0)  # Xanh dương
        },
        "IC_555": {
            "path": "../drawings/t13.png",
            "color": (0, 0, 255)  # Đỏ
        }
    }

    multi_template_matching(
        IMAGE_PATH,
        TEMPLATES_CONFIG,
        OUTPUT_PATH
    )