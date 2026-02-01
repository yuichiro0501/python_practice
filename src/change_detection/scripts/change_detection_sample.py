import numpy as np
import cv2
import os
from skimage.exposure import match_histograms

def main():
    img1 = cv2.imread(os.path.join("data", "assets", "t1_img.png"))
    img2 = cv2.imread(os.path.join("data", "assets", "t2_img.png"))

    img2_matched = match_histograms(img2, img1, channel_axis=-1)
    cv2.imwrite(os.path.join("data", "outputs", "matched_image.jpg"), img2_matched)

    diff = cv2.absdiff(img1, img2_matched)
    gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
    # gray = cv2.GaussianBlur(gray, (5, 5), 0)
    cv2.imwrite(os.path.join("data", "outputs", "blur_image.jpg"), gray)
    _, gray = cv2.threshold(gray, 100, 255, cv2.THRESH_BINARY)
    gray = cv2.morphologyEx(gray, cv2.MORPH_OPEN, np.ones((5, 5)))
    gray = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, np.ones((5, 5)), iterations=5)
    cv2.imwrite(os.path.join("data", "outputs", "difference_image.jpg"), gray)
    contours, _ = cv2.findContours(
        gray, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )
    for contour in contours:
        if cv2.contourArea(contour) > 500:
            x, y, w, h = cv2.boundingRect(contour)
            cv2.rectangle(img1, (x, y), (x + w, y + h), (0, 0, 255), 2)
    cv2.imwrite(os.path.join("data", "outputs", "detected_image.jpg"), img1)


if __name__ == "__main__":
    main()
