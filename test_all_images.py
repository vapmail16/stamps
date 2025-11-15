from enhanced_pipeline import EnhancedStampPipeline
import os
import glob

def test_all_images():
    """
    Test the enhanced pipeline with all images in the input_images folder
    """
    print("🧪 Testing Enhanced Stamp Pipeline with All Images")
    print("="*60)
    
    # Initialize pipeline
    pipeline = EnhancedStampPipeline()
    
    # Get all image files from input_images folder
    image_extensions = ['*.jpg', '*.jpeg', '*.png', '*.tiff', '*.tif']
    image_files = []
    
    for ext in image_extensions:
        image_files.extend(glob.glob(f"input_images/{ext}"))
    
    # Filter out .DS_Store and other non-image files
    image_files = [f for f in image_files if not f.endswith('.DS_Store')]
    
    if not image_files:
        print("❌ No image files found in input_images folder")
        return
    
    print(f"📸 Found {len(image_files)} images to process:")
    for img in image_files:
        print(f"   - {os.path.basename(img)}")
    
    print("\n" + "="*60)
    
    # Process each image
    all_results = []
    
    for i, image_path in enumerate(image_files, 1):
        print(f"\n🔄 Processing Image {i}/{len(image_files)}: {os.path.basename(image_path)}")
        print("-" * 50)
        
        # Create output directory for this image
        image_name = os.path.splitext(os.path.basename(image_path))[0]
        output_dir = f"processed_stamps/{image_name}"
        
        try:
            # Process the stamp sheet
            results = pipeline.process_stamp_sheet(image_path, output_dir)
            
            # Add image name to results
            results['image_name'] = os.path.basename(image_path)
            all_results.append(results)
            
            # Print summary for this image
            pipeline.print_summary(results)
            
        except Exception as e:
            print(f"❌ Error processing {image_path}: {str(e)}")
            continue
    
    # Compile overall results
    if all_results:
        print("\n" + "="*60)
        print("📊 OVERALL RESULTS SUMMARY")
        print("="*60)
        
        total_images = len(all_results)
        total_stamps = sum(r['summary']['total_stamps'] for r in all_results)
        total_identified = sum(r['summary']['identified'] for r in all_results)
        overall_success_rate = (total_identified / total_stamps * 100) if total_stamps > 0 else 0
        
        print(f"Images processed: {total_images}")
        print(f"Total stamps found: {total_stamps}")
        print(f"Successfully identified: {total_identified}")
        print(f"Overall success rate: {overall_success_rate:.1f}%")
        
        # Save combined results
        save_combined_results(all_results)
        
        print("\n✅ All images processed successfully!")
        print("📄 Check 'output/combined_results.xlsx' for detailed results")
    else:
        print("❌ No images were processed successfully")

def save_combined_results(all_results):
    """
    Save combined results from all images to Excel
    """
    import pandas as pd
    
    # Create combined catalog data
    combined_catalog = []
    combined_summary = []
    
    for result in all_results:
        # Add summary data
        summary = result['summary'].copy()
        summary['image_name'] = result['image_name']
        combined_summary.append(summary)
        
        # Add catalog data
        for stamp in result['catalog_data']:
            stamp_data = stamp.copy()
            stamp_data['source_image'] = result['image_name']
            combined_catalog.append(stamp_data)
    
    # Create DataFrames
    summary_df = pd.DataFrame(combined_summary)
    catalog_df = pd.DataFrame(combined_catalog)
    
    # Save to Excel
    output_file = "output/combined_results.xlsx"
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        summary_df.to_excel(writer, sheet_name='Summary by Image', index=False)
        catalog_df.to_excel(writer, sheet_name='All Identified Stamps', index=False)
    
    print(f"📄 Combined results saved to: {output_file}")

if __name__ == "__main__":
    test_all_images() 