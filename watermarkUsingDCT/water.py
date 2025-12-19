import os
from PIL import Image
import numpy as np
import pywt
from scipy.fftpack import dct, idct
from django.conf import settings

# Base media path
path = os.path.join(settings.BASE_DIR, "watermark/media")

# -----------------------------
# Convert image to grayscale and array
# -----------------------------
def convertImage(imagePath, size):
    img = Image.open(imagePath).resize((size, size))
    img = img.convert('L')
    array = np.array(img, dtype=float)
    return array

# -----------------------------
# Apply DCT
# -----------------------------
def applyDCT(imgArray):
    size = imgArray.shape[0]
    dctArray = np.empty((size, size))
    for i in range(0, size, 8):
        for j in range(0, size, 8):
            block = imgArray[i:i+8, j:j+8]
            dctArray[i:i+8, j:j+8] = dct(dct(block.T, norm="ortho").T, norm="ortho")
    return dctArray

# -----------------------------
# Inverse DCT
# -----------------------------
def inverseDCT(dctArray):
    size = dctArray.shape[0]
    imgArray = np.empty((size, size))
    for i in range(0, size, 8):
        for j in range(0, size, 8):
            block = dctArray[i:i+8, j:j+8]
            imgArray[i:i+8, j:j+8] = idct(idct(block.T, norm="ortho").T, norm="ortho")
    return imgArray

# -----------------------------
# Embed watermark into DCT blocks
# -----------------------------
def embedWatermark(coverArray, watermarkArray):
    watermarkFlat = watermarkArray.ravel()
    ind = 0
    for i in range(0, coverArray.shape[0], 8):
        for j in range(0, coverArray.shape[1], 8):
            if ind < len(watermarkFlat):
                block = coverArray[i:i+8, j:j+8]
                block[5, 5] = watermarkFlat[ind]
                coverArray[i:i+8, j:j+8] = block
                ind += 1
    return coverArray

# -----------------------------
# Extract watermark
# -----------------------------
def extractWatermark(dctArray, size=128):
    watermark = []
    for i in range(0, dctArray.shape[0], 8):
        for j in range(0, dctArray.shape[1], 8):
            block = dctArray[i:i+8, j:j+8]
            watermark.append(block[5, 5])
    watermark = np.array(watermark).reshape(size, size)
    return np.uint8(watermark)

# -----------------------------
# Save image
# -----------------------------
def saveImage(array, savePath):
    array = np.clip(array, 0, 255).astype(np.uint8)
    img = Image.fromarray(array)
    img.save(savePath)

# -----------------------------
# Main watermark function
# -----------------------------
def watermarkImage(coverFile, watermarkFile):
    # Save uploaded files to disk
    cover_path = os.path.join(path, "input/cover.jpg")
    watermark_path = os.path.join(path, "input/watermark.png")

    os.makedirs(os.path.join(path, "input"), exist_ok=True)
    os.makedirs(os.path.join(path, "processedInputImage"), exist_ok=True)
    os.makedirs(os.path.join(path, "result"), exist_ok=True)

    with open(cover_path, "wb") as f:
        for chunk in coverFile.chunks():
            f.write(chunk)

    with open(watermark_path, "wb") as f:
        for chunk in watermarkFile.chunks():
            f.write(chunk)

    # Convert images
    coverArray = convertImage(cover_path, 2048)
    watermarkArray = convertImage(watermark_path, 128)

    # DWT
    coeffs = list(pywt.wavedec2(coverArray, 'haar', level=1))
    dctArray = applyDCT(coeffs[0])
    dctArray = embedWatermark(dctArray, watermarkArray)
    coeffs[0] = inverseDCT(dctArray)

    # Reconstruct image
    watermarked = pywt.waverec2(coeffs, 'haar')
    saveImage(watermarked, os.path.join(path, "result/WatermarkedImage.jpg"))

    # Recover watermark
    coeffs_rec = list(pywt.wavedec2(watermarked, 'haar', level=1))
    dct_rec = applyDCT(coeffs_rec[0])
    recovered = extractWatermark(dct_rec, 128)
    saveImage(recovered, os.path.join(path, "result/recoveredWatermark.jpg"))
