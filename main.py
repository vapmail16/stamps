
from roboflow_detector import detect_and_crop_stamps_roboflow
from ocr_extraction import extract_ocr_from_folder
import pandas as pd
import os

INPUT_IMAGE = "input_images/sample_sheet.jpg"
CROPPED_DIR = "cropped_stamps"
OUTPUT_FILE = "output/ocr_results.xlsx"

def main():
    detect_and_crop_stamps_roboflow(INPUT_IMAGE, CROPPED_DIR)
    ocr_data = extract_ocr_from_folder(CROPPED_DIR)
    df = pd.DataFrame(ocr_data)
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    df.to_excel(OUTPUT_FILE, index=False)
    print(f"📄 OCR results saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
