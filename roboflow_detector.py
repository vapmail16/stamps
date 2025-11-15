
import os
import cv2
from dotenv import load_dotenv
from inference_sdk import InferenceHTTPClient

# Load environment variables
load_dotenv()
API_KEY = os.getenv("ROBOFLOW_API_KEY")
API_URL = os.getenv("ROBOFLOW_API_URL", "https://serverless.roboflow.com")
MODEL_ID = os.getenv("ROBOFLOW_MODEL_ID", "stamp-recognition-sdoan/3")

CLIENT = InferenceHTTPClient(api_url=API_URL, api_key=API_KEY)

def detect_and_crop_stamps_roboflow(image_path, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    image = cv2.imread(image_path)
    if image is None:
        print(f"❌ Failed to read image: {image_path}")
        return

    result = CLIENT.infer(image_path, model_id=MODEL_ID)
    predictions = result.get("predictions", [])

    if not predictions:
        print("⚠️ Roboflow returned 0 predictions. Debug image will still be saved.")

    # Draw debug boxes
    debug_img = image.copy()
    count = 0
    for pred in predictions:
        x, y, w, h = int(pred['x']), int(pred['y']), int(pred['width']), int(pred['height'])
        conf = pred.get('confidence', 0)
        x1, y1 = max(x - w // 2, 0), max(y - h // 2, 0)
        x2, y2 = x + w // 2, y + h // 2

        # Draw box
        cv2.rectangle(debug_img, (x1, y1), (x2, y2), (0, 255, 0), 2)
        label = f"{conf:.2f}"
        cv2.putText(debug_img, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        # Save cropped stamp
        stamp_crop = image[y1:y2, x1:x2]
        crop_path = os.path.join(output_dir, f"stamp_{count}.jpg")
        cv2.imwrite(crop_path, stamp_crop)
        count += 1

    # Save debug image
    debug_path = os.path.join(output_dir, "debug_output.jpg")
    cv2.imwrite(debug_path, debug_img)
    print(f"🖼️ Debug image saved at: {debug_path}")
    print(f"✅ Roboflow: Detected and saved {count} stamps to '{output_dir}'")
