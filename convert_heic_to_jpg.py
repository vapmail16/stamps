import os
import subprocess

input_folder = "training_data/HEIC"
output_folder = "input_images"
os.makedirs(output_folder, exist_ok=True)

heic_files = [f for f in os.listdir(input_folder) if f.lower().endswith(".heic")]

if not heic_files:
    print("❌ No HEIC files found in training_data/HEIC/")
    exit()

converted_count = 0
for heic in heic_files:
    input_path = os.path.join(input_folder, heic)
    output_filename = os.path.splitext(heic)[0] + ".jpg"
    output_path = os.path.join(output_folder, output_filename)

    result = subprocess.run(["sips", "-s", "format", "jpeg", input_path, "--out", output_path], capture_output=True)

    if result.returncode == 0:
        print(f"✅ Converted: {output_filename}")
        converted_count += 1
    else:
        print(f"⚠️ Failed to convert: {heic}")
        print(result.stderr.decode())

print(f"\n🎯 Total converted: {converted_count} JPGs in '{output_folder}'")
