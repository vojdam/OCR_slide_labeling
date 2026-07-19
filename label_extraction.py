from tifffile import imread
import numpy as np

# import matplotlib.pyplot as plt
import cv2


def get_cropped_thumbnail(path: str) -> np.ndarray:
    # read and crop img
    thumb = imread(path, key=0)
    return thumb[:500, :, :]


def binarize(image: np.ndarray) -> np.ndarray:
    # to gray
    grayscale = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)

    # denoising
    grayscale = cv2.medianBlur(grayscale, 3)

    # normalize contrast
    grayscale = cv2.normalize(grayscale, None, 0, 255, cv2.NORM_MINMAX)

    binary = cv2.adaptiveThreshold(
        grayscale,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        blockSize=81,
        C=2,
    )
    return binary


def rotate_180(image: np.ndarray) -> np.ndarray:
    M = image.shape[0]
    N = image.shape[1]
    out = image.copy()
    for i in range(M):
        for j in range(N):
            out[i, N - 1 - j] = image[M - 1 - i, j]
    return out


def extract_label(path: str) -> np.ndarray:
    image = get_cropped_thumbnail(path)
    image = binarize(image)
    image = rotate_180(image)

    image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
    return image
