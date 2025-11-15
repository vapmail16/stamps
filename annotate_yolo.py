import cv2
import os

INPUT_DIR = "training_data/crops"
OUTPUT_EXT = ".txt"
CLASS_ID = 0  # class for stamp

drawing = False
start_point = (-1, -1)
end_point = (-1, -1)
current_img = None
current_filename = None
scale = 1.0

def draw_rect(event, x, y, flags, param):
    global drawing, start_point, end_point, current_img

    if event == cv2.EVENT_LBUTTONDOWN:
        drawing = True
        start_point = (x, y)

    elif event == cv2.EVENT_MOUSEMOVE and drawing:
        temp = current_img.copy()
        cv2.rectangle(temp, start_point, (x, y), (0, 255, 0), 2)
        cv2.imshow("Annotator", temp)

    elif event == cv2.EVENT_LBUTTONUP:
        drawing = False
        end_point = (x, y)
        save_annotation(start_point, end_point)

def save_annotation(p1, p2):
    global current_filename, current_img

    h, w = current_img.shape[:2]
    x1, y1 = p1
    x2, y2 = p2
    x1, x2 = sorted([x1, x2])
    y1, y2 = sorted([y1, y2])

    # Normalize to YOLO format
    cx = ((x1 + x2) / 2) / w
    cy = ((y1 + y2) / 2) / h
    bw = (x2 - x1) / w
    bh = (y2 - y1) / h

    txt_path = os.path.splitext(current_filename)[0] + OUTPUT_EXT
    with open(txt_path, "w") as f:
        f.write(f"{CLASS_ID} {cx:.6f} {cy:.6f} {bw:.6f} {bh:.6f}\n")
    print(f"✅ Annotation saved: {txt_path}")

def annotate():
    global current_img, current_filename

    image_files = sorted([
        f for f in os.listdir(INPUT_DIR)
        if f.lower().endswith((".jpg", ".jpeg", ".png"))
    ])

    for file in image_files:
        path = os.path.join(INPUT_DIR, file)
        current_img = cv2.imread(path)
        current_filename = os.path.join(INPUT_DIR, file)

        print(f"\n🖼️ Annotating: {file}")
        cv2.namedWindow("Annotator")
        cv2.setMouseCallback("Annotator", draw_rect)
        cv2.imshow("Annotator", current_img)
        print("🖱️ Draw box and release. Press 'n' for next image. Press 'q' to quit.")

        while True:
            key = cv2.waitKey(0) & 0xFF
            if key == ord("n"):
                break
            elif key == ord("q"):
                cv2.destroyAllWindows()
                return

    cv2.destroyAllWindows()

if __name__ == "__main__":
    annotate()
