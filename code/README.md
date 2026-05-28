# 📐 Pattern-Based Drawing Analyzer

Dự án này là một ứng dụng Web (được xây dựng bằng Streamlit) sử dụng các kỹ thuật Computer Vision truyền thống (OpenCV) để tự động hóa việc nhận diện, định vị và đếm số lượng các chi tiết/linh kiện trên bản vẽ kỹ thuật (ví dụ: BOM, sơ đồ mạch) dựa trên các ảnh mẫu (template) do người dùng cung cấp.

---

## 📁 Cấu trúc thư mục và Mô tả File

| File / Thư mục | Chức năng |
| :--- | :--- |
| `app.py` | **File chạy chính của ứng dụng.** Khởi tạo giao diện Web bằng Streamlit, xử lý tương tác của người dùng (tải ảnh, quản lý pattern) và gọi luồng xử lý lõi. |
| `multi_template_matching.py` | Luồng thực thi chính của thuật toán (Orchestrator). Chịu trách nhiệm xoay ảnh mẫu, gọi hàm scaling, tổng hợp box và vẽ kết quả. |
| `pyramid_scaling.py` | Chứa logic **Image Pyramid**. Resize ảnh gốc ở nhiều kích thước khác nhau và thực hiện `cv2.matchTemplate` để tìm các linh kiện có kích thước bị sai lệch so với mẫu. |
| `nms.py` | Tiện ích **Non-Maximum Suppression**. Chịu trách nhiệm lọc bỏ các khung hình (bounding box) bị trùng lặp trên cùng một vị trí dựa trên chỉ số IoU. |
| `preprocessing.py` | Tiện ích tiền xử lý ảnh. Chứa hàm chạy **Bilateral Filter** giúp giảm nhiễu nhưng vẫn giữ được độ sắc nét của các đường nét kỹ thuật trên bản vẽ. |
| `.env` | File cấu hình các tham số môi trường (ngưỡng scale, số bước scale, góc xoay, ngưỡng độ tin cậy) mà không cần can thiệp vào code gốc. |
| `requirements.txt` | Danh sách các thư viện Python cần thiết để chạy dự án (ví dụ: `opencv-python`, `streamlit`, `numpy`, `python-dotenv`). |
| `background.png` | Ảnh nền (Background) dùng để trang trí giao diện Streamlit trong `app.py`. |
| `pipeline_compact.html` / `pipeline.html` | Sơ đồ Pipeline trực quan minh họa luồng hoạt động của hệ thống từ đầu vào đến đầu ra. |

---

## 🚀 Hướng dẫn cài đặt và chạy ứng dụng

### Bước 1: Cài đặt môi trường ảo (Khuyến nghị)
Bạn nên tạo một môi trường ảo (Virtual Environment) để cài đặt các thư viện mà không ảnh hưởng đến hệ thống:
```bash
python -m venv .venv

# Kích hoạt trên Windows:
.venv\Scripts\activate

# Kích hoạt trên MacOS/Linux:
source .venv/bin/activate
```

### Bước 2: Cài đặt các thư viện phụ thuộc
Đảm bảo bạn đang ở trong thư mục `code` (nơi chứa file `requirements.txt`) và chạy lệnh:
```bash
pip install -r requirements.txt
```

### Bước 3: Khởi chạy ứng dụng Streamlit
Chạy lệnh sau trong terminal để khởi động giao diện Web:
```bash
streamlit run app.py
```
Sau khi chạy lệnh, trình duyệt sẽ tự động mở lên tại địa chỉ `http://localhost:8501`.

### Bước 4: Sử dụng
1. Tại bảng bên trái, bấm **Thêm Pattern** để tải lên ảnh cắt của linh kiện bạn muốn tìm, đặt tên và chọn màu.
2. Tải lên **Bản vẽ chính** (ảnh chứa toàn cảnh các linh kiện).
3. Bấm **XỬ LÝ & PHÂN TÍCH** và đợi hệ thống chạy.
4. Xem kết quả ở cột bên phải, bạn có thể tải về ảnh đã được khoanh vùng (bounding box) và file JSON chứa dữ liệu tọa độ chi tiết.
