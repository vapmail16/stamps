from enhanced_pipeline import EnhancedStampPipeline
import os

def test_pipeline():
    """
    Test the enhanced pipeline with a sample stamp sheet
    """
    print("🧪 Testing Enhanced Stamp Pipeline")
    print("="*50)
    
    # Initialize pipeline
    pipeline = EnhancedStampPipeline()
    
    # Check if sample image exists
    input_image = "input_images/sample_sheet.jpg"
    if not os.path.exists(input_image):
        print(f"❌ Sample image not found: {input_image}")
        print("Please place a stamp sheet image in the input_images folder")
        return
    
    # Process the stamp sheet
    print(f"📸 Processing: {input_image}")
    results = pipeline.process_stamp_sheet(input_image, "test_processed_stamps")
    
    # Print results
    pipeline.print_summary(results)
    
    # Save to Excel
    pipeline.save_results(results, "output/test_results.xlsx")
    
    print("\n✅ Test completed successfully!")
    print("📁 Check the 'test_processed_stamps' folder for individual stamp images")
    print("📄 Check 'output/test_results.xlsx' for detailed results")

if __name__ == "__main__":
    test_pipeline() 