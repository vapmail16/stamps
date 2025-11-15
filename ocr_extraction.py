
import pytesseract
from PIL import Image
import os
import pytesseract
pytesseract.pytesseract.tesseract_cmd = "/usr/local/bin/tesseract"


def extract_ocr_from_folder(input_folder):
    results = []
    for fname in os.listdir(input_folder):
        if not fname.lower().endswith(('.png', '.jpg', '.jpeg')):
            continue
        path = os.path.join(input_folder, fname)
        text = pytesseract.image_to_string(Image.open(path))
        results.append({"filename": fname, "text": text.strip()})
    return results
