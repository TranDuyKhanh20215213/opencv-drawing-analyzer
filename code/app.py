import streamlit as st
import os
import json
import cv2
from PIL import Image
import io
import tempfile
import base64
from multi_template_matching import multi_template_matching
from dotenv import load_dotenv

load_dotenv()

# --- CẤU HÌNH TRANG ---
st.set_page_config(page_title="Pattern-Based Drawing Analyzer", layout="wide")


# --- TỐI ƯU HÓA: CACHE ẢNH NỀN ĐỂ CHỐNG LAG ---
@st.cache_data
def get_base64_of_bin_file(bin_file):
    """Đọc file và chuyển sang base64, lưu vào cache để tránh xử lý lại nhiều lần"""
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()


def add_bg_from_local(image_file):
    """Chèn ảnh nền vào CSS"""
    if os.path.exists(image_file):
        encoded_string = get_base64_of_bin_file(image_file)
        st.markdown(
            f"""
            <style>
            .stApp {{
                background-image: url(data:image/png;base64,{encoded_string});
                background-size: cover;
                background-position: center;
                background-repeat: no-repeat;
                background-attachment: fixed;
            }}
            /* Làm mờ nhẹ nền các khối chức năng để chữ dễ đọc hơn trên background */
            [data-testid="stExpander"], [data-testid="stFileUploader"], .st-emotion-cache-1wmy9hl {{
                background-color: rgba(255, 255, 255, 0.9);
                border-radius: 10px;
                padding: 10px;
            }}
            </style>
            """,
            unsafe_allow_html=True
        )


# Gọi hàm set background (đảm bảo file background.png nằm cùng thư mục)
add_bg_from_local("./background.png")


# Hàm phụ trợ chuyển mã màu Hex (Streamlit) sang BGR (OpenCV)
def hex_to_bgr(hex_color):
    hex_color = hex_color.lstrip('#')
    r, g, b = tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))
    return (b, g, r)


# ================= KHỞI TẠO STATE & LOAD DỮ LIỆU SẴN =================
if "patterns" not in st.session_state:
    st.session_state.patterns = {}

    # ĐÃ CẬP NHẬT: Đường dẫn trỏ vào thư mục ./drawings/
    default_patterns = [
        {"name": "Bridge Rectifier", "path": "../drawings/BRIDGE RECTIFIER.png", "color": "#FF0000"},  # Màu đỏ
        {"name": "Fuse", "path": "../drawings/FUSE.png", "color": "#00FF00"},                          # Màu xanh lá
        {"name": "Resistor", "path": "../drawings/RESISTOR.png", "color": "#0000FF"}                  # Màu xanh dương
    ]

    # Tự động đọc file từ thư mục drawings nếu tồn tại
    for p in default_patterns:
        if os.path.exists(p["path"]):
            with open(p["path"], "rb") as f:
                st.session_state.patterns[p["name"]] = {
                    "image_bytes": f.read(),
                    "color_hex": p["color"],
                    "color_bgr": hex_to_bgr(p["color"])
                }

if "analysis_done" not in st.session_state:
    st.session_state.analysis_done = False


# --- POP-UP THÊM PATTERN ---
@st.dialog("➕ Thêm Pattern mới")
def add_pattern_dialog():
    st.write("Vui lòng điền thông tin để thêm pattern nhận diện mới.")
    p_name = st.text_input("Tên linh kiện / Pattern", placeholder="VD: Cửa sổ, Tụ điện...")
    p_image = st.file_uploader("Tải ảnh Pattern lên", type=['png', 'jpg', 'jpeg'], key="p_uploader")
    p_color = st.color_picker("Chọn màu đánh dấu", "#FF0000")

    if st.button("Lưu Pattern", type="primary", use_container_width=True):
        if p_name and p_image:
            if p_name in st.session_state.patterns:
                st.warning("Tên Pattern đã tồn tại! Vui lòng chọn tên khác.")
            else:
                st.session_state.patterns[p_name] = {
                    "image_bytes": p_image.getvalue(),
                    "color_hex": p_color,
                    "color_bgr": hex_to_bgr(p_color)
                }
                st.success(f"Đã thêm pattern: {p_name}")
                st.rerun()
        else:
            st.error("Vui lòng nhập tên và tải ảnh pattern lên.")


# ================= GIAO DIỆN CHÍNH =================
st.title("📐 PATTERN-BASED DRAWING ANALYZER")

# BỐ CỤC: Thêm gap="large" để tạo khoảng trống rõ ràng giữa 2 cột Trái - Phải
col_left, col_right = st.columns([1, 1.2], gap="large")

# ================= CỘT TRÁI: QUẢN LÝ INPUT =================
with col_left:
    st.header("1. Cài đặt đầu vào")

    # --- QUẢN LÝ PATTERNS ---
    with st.expander("⚙️ Quản lý Patterns", expanded=True):
        if st.button("➕ Thêm Pattern", use_container_width=True):
            add_pattern_dialog()

        st.markdown("---")

        st.subheader("Danh sách Pattern hiện tại")
        if not st.session_state.patterns:
            st.info("Chưa có pattern nào được tự động load. Hãy kiểm tra lại thư mục './drawings/'.")
        else:
            for name, data in list(st.session_state.patterns.items()):
                c1, c2, c3, c4 = st.columns([1, 1.5, 2, 1.2], vertical_alignment="center")

                with c1:
                    st.color_picker("Màu", data["color_hex"], key=f"color_{name}", disabled=True,
                                    label_visibility="collapsed")

                with c2:
                    st.write(f"**{name}**")

                with c3:
                    img_display = Image.open(io.BytesIO(data["image_bytes"]))
                    img_display.thumbnail((80, 80))
                    st.image(img_display)

                with c4:
                    if st.button("❌ Xóa", key=f"del_{name}"):
                        del st.session_state.patterns[name]
                        st.rerun()

    # --- UPLOAD BẢN VẼ CHÍNH ---
    st.markdown("---")

    # ĐÃ CẬP NHẬT: Đường dẫn bản vẽ mặc định nằm trong thư mục drawings
    default_drawing_path = "../drawings/1.png"
    has_default_drawing = os.path.exists(default_drawing_path)

    main_drawing = st.file_uploader(
        "📂 Tải bản vẽ cần phân tích lên",
        type=['png', 'jpg', 'jpeg'],
        help="Nếu không tải file mới, hệ thống sẽ tự động dùng bản vẽ mặc định './drawings/1.png'."
    )

    # Khối xử lý ưu tiên file upload, nếu không có thì lấy file mẫu trong thư mục drawings
    drawing_bytes = None
    if main_drawing:
        drawing_bytes = main_drawing.getvalue()
        st.image(main_drawing, caption="Bản vẽ đã tải lên", use_container_width=True)
    elif has_default_drawing:
        with open(default_drawing_path, "rb") as f:
            drawing_bytes = f.read()
        st.image(drawing_bytes, caption="Bản vẽ mặc định (drawings/1.png)", use_container_width=True)

    # --- NÚT ANALYZE ---
    if st.button("🚀 XỬ LÝ & PHÂN TÍCH", type="primary", use_container_width=True):
        if not drawing_bytes:
            st.error("Vui lòng tải bản vẽ lên hoặc kiểm tra lại file './drawings/1.png'.")
        elif not st.session_state.patterns:
            st.error("Vui lòng thêm hoặc load ít nhất 1 pattern để tìm kiếm.")
        else:
            with st.spinner("Đang phân tích bản vẽ, vui lòng đợi..."):
                temp_dir = tempfile.mkdtemp()

                main_image_path = os.path.join(temp_dir, "main_drawing.png")
                with open(main_image_path, "wb") as f:
                    f.write(drawing_bytes)

                templates_config = {}
                for name, data in st.session_state.patterns.items():
                    pattern_path = os.path.join(temp_dir, f"{name}.png")
                    with open(pattern_path, "wb") as f:
                        f.write(data["image_bytes"])

                    templates_config[name] = {
                        "path": pattern_path,
                        "color": data["color_bgr"]
                    }

                output_image_path = os.path.join(temp_dir, "output.png")
                output_json_path = os.path.join(temp_dir, "output.json")

                try:
                    multi_template_matching(main_image_path, templates_config, output_image_path)

                    st.session_state.output_image_path = output_image_path
                    st.session_state.output_json_path = output_json_path
                    st.session_state.analysis_done = True
                    st.success("Phân tích hoàn tất!")
                except Exception as e:
                    st.error(f"Đã xảy ra lỗi trong quá trình xử lý: {e}")

# ================= CỘT PHẢI: KẾT QUẢ OUTPUT =================
with col_right:
    st.header("2. Kết quả Output")

    if st.session_state.analysis_done:
        st.subheader("Ảnh đã xử lý")
        result_img = Image.open(st.session_state.output_image_path)

        st.image(result_img, caption="Kết quả nhận diện", use_container_width=True)

        st.markdown("---")

        st.subheader("Tải xuống kết quả")

        # --- NÚT TẢI XUỐNG ẢNH ---
        with open(st.session_state.output_image_path, "rb") as img_file:
            st.download_button(
                label="🖼️ Tải xuống ảnh kết quả",
                data=img_file,
                file_name="ket_qua_nhan_dien.png",
                mime="image/png",
                use_container_width=True
            )

        # --- NÚT TẢI XUỐNG JSON ---
        with open(st.session_state.output_json_path, "r", encoding="utf-8") as f:
            json_content = f.read()

        st.download_button(
            label="⬇️ Tải xuống toàn bộ file JSON",
            data=json_content,
            file_name="ket_qua_nhan_dien.json",
            mime="application/json",
            use_container_width=True
        )

        st.markdown("---")

        # --- HIỂN THỊ JSON PREVIEW ---
        st.subheader("File JSON (Preview)")
        json_lines = json_content.split('\n')
        preview_lines = json_lines[:10]
        preview_text = '\n'.join(preview_lines)
        if len(json_lines) > 10:
            preview_text += '\n\n... [Tải xuống để xem toàn bộ]'

        st.code(preview_text, language='json')

    else:
        st.info("Kết quả sẽ hiển thị ở đây sau khi bạn nhấn nút 'XỬ LÝ & PHÂN TÍCH'.")