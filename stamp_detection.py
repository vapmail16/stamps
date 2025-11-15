
import cv2
import os

def detect_and_crop_stamps(input_path, output_dir, grid_rows=10, grid_cols=10):
    image = cv2.imread(input_path)
    if image is None:
        print(f"Failed to load image: {input_path}")
        return

    height, width, _ = image.shape
    stamp_height = height // grid_rows
    stamp_width = width // grid_cols

    base_name = os.path.splitext(os.path.basename(input_path))[0]

    os.makedirs(output_dir, exist_ok=True)
    count = 0

    for i in range(grid_rows):
        for j in range(grid_cols):
            y1 = i * stamp_height
            y2 = (i + 1) * stamp_height
            x1 = j * stamp_width
            x2 = (j + 1) * stamp_width

            stamp_crop = image[y1:y2, x1:x2]
            stamp_filename = f"{base_name}_r{i}_c{j}.jpg"
            stamp_path = os.path.join(output_dir, stamp_filename)
            cv2.imwrite(stamp_path, stamp_crop)
            count += 1

    print(f"Extracted {count} stamps from {input_path}")
