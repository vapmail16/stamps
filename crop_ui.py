import cv2
import os

INPUT_DIR = "input_images"
OUTPUT_DIR = "training_data/crops"
TRACKER_FILE = ".processed.txt"

os.makedirs(OUTPUT_DIR, exist_ok=True)

drawing = False
start_point = (-1, -1)
end_point = (-1, -1)
crop_count = len(os.listdir(OUTPUT_DIR))
image = None
clone = None

def draw_rectangle(event, x, y, flags, param):
    global start_point, end_point, drawing, image, crop_count

    if event == cv2.EVENT_LBUTTONDOWN:
        drawing = True
        start_point = (x, y)

    elif event == cv2.EVENT_MOUSEMOVE and drawing:
        temp = clone.copy()
        cv2.rectangle(temp, start_point, (x, y), (0, 255, 0), 2)
        cv2.imshow("Crop Tool", temp)

    elif event == cv2.EVENT_LBUTTONUP:
        drawing = False
        end_point = (x, y)
        x1, x2 = sorted([start_point[0], end_point[0]])
        y1, y2 = sorted([start_point[1], end_point[1]])
        min_width, min_height = 5, 5
        if (x2 - x1) >= min_width and (y2 - y1) >= min_height:
            crop = image[y1:y2, x1:x2]
            cv2.imshow("Confirm Crop (y/n)", crop)
            print("🔍 Press 'y' to save this crop, 'n' to discard.")
            while True:
                key = cv2.waitKey(0) & 0xFF
                if key == ord("y"):
                    filename = os.path.join(OUTPUT_DIR, f"stamp_{crop_count:03}.jpg")
                    cv2.imwrite(filename, crop)
                    print(f"✅ Saved: {filename}")
                    crop_count += 1
                    break
                elif key == ord("n"):
                    print("❌ Discarded crop.")
                    break
            cv2.destroyWindow("Confirm Crop (y/n)")
        cv2.imshow("Crop Tool", clone)

def load_processed_list():
    if not os.path.exists(TRACKER_FILE):
        return set()
    with open(TRACKER_FILE, "r") as f:
        return set(line.strip() for line in f)

def save_processed(filename):
    with open(TRACKER_FILE, "a") as f:
        f.write(filename + "\n")

def main():
    processed = load_processed_list()
    images = sorted([f for f in os.listdir(INPUT_DIR) if f.lower().endswith(".jpg")])

    for filename in images:
        if filename in processed:
            continue

        global image, clone
        path = os.path.join(INPUT_DIR, filename)
        image = cv2.imread(path)
        if image is None:
            print(f"❌ Could not open image: {filename}")
            continue

        clone = image.copy()
        print(f"\n🖼️ Now cropping: {filename}")
        cv2.namedWindow("Crop Tool")
        cv2.setMouseCallback("Crop Tool", draw_rectangle)
        cv2.imshow("Crop Tool", image)

        print("🖱️ Draw boxes. Press 'q' when done with this image.")
        while True:
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break

        save_processed(filename)
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
