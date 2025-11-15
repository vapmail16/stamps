import os
import shutil
import random
from pathlib import Path
import zipfile

class RoboflowTrainingPreparer:
    """
    Prepare training data for Roboflow training
    """
    
    def __init__(self, source_dir="training_data/crops", output_dir="roboflow_training"):
        self.source_dir = source_dir
        self.output_dir = output_dir
        self.train_ratio = 0.7
        self.val_ratio = 0.2
        self.test_ratio = 0.1
        
    def prepare_dataset(self):
        """
        Prepare the complete dataset for Roboflow training
        """
        print("🔄 Preparing Roboflow Training Dataset")
        print("="*50)
        
        # Get all image files
        image_files = self._get_image_files()
        
        if not image_files:
            print("❌ No image files found!")
            return
        
        print(f"📸 Found {len(image_files)} training images")
        
        # Split into train/val/test
        train_files, val_files, test_files = self._split_dataset(image_files)
        
        print(f"📊 Dataset split:")
        print(f"   Train: {len(train_files)} images")
        print(f"   Validation: {len(val_files)} images")
        print(f"   Test: {len(test_files)} images")
        
        # Create directory structure
        self._create_directories()
        
        # Copy files to appropriate directories
        self._copy_files(train_files, "train")
        self._copy_files(val_files, "valid")
        self._copy_files(test_files, "test")
        
        # Create dataset.yaml
        self._create_dataset_yaml()
        
        # Create Roboflow export
        self._create_roboflow_export()
        
        print("✅ Dataset preparation complete!")
        print(f"📁 Output directory: {self.output_dir}")
        
    def _get_image_files(self):
        """Get all image files with their corresponding annotation files"""
        image_files = []
        
        for file in os.listdir(self.source_dir):
            if file.lower().endswith(('.jpg', '.jpeg', '.png')):
                base_name = os.path.splitext(file)[0]
                annotation_file = f"{base_name}.txt"
                
                # Check if annotation exists
                if os.path.exists(os.path.join(self.source_dir, annotation_file)):
                    image_files.append(base_name)
        
        return sorted(image_files)
    
    def _split_dataset(self, files):
        """Split dataset into train/validation/test sets"""
        random.shuffle(files)
        
        total = len(files)
        train_end = int(total * self.train_ratio)
        val_end = train_end + int(total * self.val_ratio)
        
        train_files = files[:train_end]
        val_files = files[train_end:val_end]
        test_files = files[val_end:]
        
        return train_files, val_files, test_files
    
    def _create_directories(self):
        """Create the required directory structure"""
        directories = [
            f"{self.output_dir}/train/images",
            f"{self.output_dir}/train/labels",
            f"{self.output_dir}/valid/images",
            f"{self.output_dir}/valid/labels",
            f"{self.output_dir}/test/images",
            f"{self.output_dir}/test/labels"
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
    
    def _copy_files(self, files, split_name):
        """Copy image and annotation files to the specified split directory"""
        print(f"📁 Copying {len(files)} files to {split_name}...")
        
        for base_name in files:
            # Copy image file
            image_extensions = ['.jpg', '.jpeg', '.png']
            image_src = None
            
            for ext in image_extensions:
                src_path = os.path.join(self.source_dir, f"{base_name}{ext}")
                if os.path.exists(src_path):
                    image_src = src_path
                    break
            
            if image_src:
                dst_path = os.path.join(self.output_dir, split_name, "images", f"{base_name}.jpg")
                shutil.copy2(image_src, dst_path)
            
            # Copy annotation file
            annotation_src = os.path.join(self.source_dir, f"{base_name}.txt")
            if os.path.exists(annotation_src):
                dst_path = os.path.join(self.output_dir, split_name, "labels", f"{base_name}.txt")
                shutil.copy2(annotation_src, dst_path)
    
    def _create_dataset_yaml(self):
        """Create dataset.yaml file for YOLO training"""
        yaml_content = f"""# YOLO Dataset Configuration
path: {os.path.abspath(self.output_dir)}
train: train/images
val: valid/images
test: test/images

# Classes
nc: 1  # number of classes
names: ['stamp']  # class names

# Dataset statistics
# Total images: {len(self._get_image_files())}
# Classes: 1 (stamp)
"""
        
        yaml_path = os.path.join(self.output_dir, "dataset.yaml")
        with open(yaml_path, 'w') as f:
            f.write(yaml_content)
        
        print(f"📄 Created dataset.yaml: {yaml_path}")
    
    def _create_roboflow_export(self):
        """Create a zip file ready for Roboflow upload"""
        zip_path = f"{self.output_dir}/roboflow_dataset.zip"
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(self.output_dir):
                for file in files:
                    if not file.endswith('.zip'):  # Don't include the zip file itself
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, self.output_dir)
                        zipf.write(file_path, arcname)
        
        print(f"📦 Created Roboflow export: {zip_path}")
    
    def print_upload_instructions(self):
        """Print instructions for uploading to Roboflow"""
        print("\n" + "="*60)
        print("🚀 UPLOAD TO ROBOFLOW INSTRUCTIONS")
        print("="*60)
        print("1. Go to https://roboflow.com/")
        print("2. Create a new project")
        print("3. Choose 'Object Detection' as project type")
        print("4. Upload the zip file: roboflow_dataset.zip")
        print("5. Set class name as 'stamp'")
        print("6. Start training!")
        print("="*60)


def main():
    """Main function to prepare the dataset"""
    preparer = RoboflowTrainingPreparer()
    preparer.prepare_dataset()
    preparer.print_upload_instructions()


if __name__ == "__main__":
    main() 