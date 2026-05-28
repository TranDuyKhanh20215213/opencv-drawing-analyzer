import cv2

def preprocess_image(img_rgb):
    """
    Tiền xử lý ảnh đầu vào để lọc mờ nhiễu mà vẫn giữ lại các đường biên.
    Sử dụng thuật toán Bilateral Filter.
    """
    # d: Đường kính của mỗi vùng lân cận pixel
    # sigmaColor: Giá trị càng lớn thì các màu khác biệt nhau càng nhiều mới được xem là cạnh và không bị làm mờ
    # sigmaSpace: Giá trị càng lớn thì các pixel ở xa nhau hơn sẽ được xem xét với nhau
    processed_img = cv2.bilateralFilter(img_rgb, d=9, sigmaColor=75, sigmaSpace=75)
    return processed_img
