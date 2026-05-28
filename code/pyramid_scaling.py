import cv2
import numpy as np

def pyramid_scaling_match(img_gray, template, threshold, scale_start, scale_end, scale_steps):
    tH, tW = template.shape[:2]
    matched_boxes = []

    for scale in np.linspace(scale_start, scale_end, int(scale_steps))[::-1]:
        width = int(img_gray.shape[1] * scale)
        height = int(img_gray.shape[0] * scale)
        resized_img = cv2.resize(img_gray, (width, height))

        r = img_gray.shape[1] / float(resized_img.shape[1])

        if resized_img.shape[0] < tH or resized_img.shape[1] < tW:
            break

        result = cv2.matchTemplate(resized_img, template, cv2.TM_CCOEFF_NORMED)
        (yCoords, xCoords) = np.where(result >= threshold)

        for (y, x) in zip(yCoords, xCoords):
            score = result[y, x]
            startX, startY = int(x * r), int(y * r)
            endX, endY = int((x + tW) * r), int((y + tH) * r)
            matched_boxes.append([startX, startY, endX, endY, score])
            
    return matched_boxes
