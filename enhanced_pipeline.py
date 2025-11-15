import os
import cv2
import pandas as pd
from typing import List, Dict, Tuple
from roboflow_detector import detect_and_crop_stamps_roboflow
from ocr_extraction import extract_ocr_from_folder
from colnect_api import StampIdentifier
import time

class EnhancedStampPipeline:
    """
    Enhanced pipeline that processes stamp sheets and identifies stamps using Colnect API
    """
    
    def __init__(self):
        self.stamp_identifier = StampIdentifier()
        self.results = []
    
    def process_stamp_sheet(self, input_image: str, output_dir: str = "processed_stamps") -> Dict:
        """
        Process a stamp sheet: detect, crop, OCR, and identify stamps
        
        Args:
            input_image: Path to the stamp sheet image
            output_dir: Directory to save processed stamps
            
        Returns:
            Dictionary with processing results and identified stamps
        """
        print(f"🔄 Processing stamp sheet: {input_image}")
        
        # Step 1: Detect and crop individual stamps
        print("📸 Step 1: Detecting and cropping stamps...")
        detect_and_crop_stamps_roboflow(input_image, output_dir)
        
        # Step 2: Extract OCR from cropped stamps
        print("🔍 Step 2: Extracting OCR text...")
        ocr_results = extract_ocr_from_folder(output_dir)
        
        # Step 3: Identify stamps using Colnect API
        print("🌐 Step 3: Identifying stamps with Colnect API...")
        identified_stamps = self._identify_stamps_with_colnect(ocr_results, output_dir)
        
        # Step 4: Compile results
        final_results = self._compile_results(identified_stamps)
        
        print(f"✅ Processing complete! Found {len(final_results)} stamps")
        return final_results
    
    def _identify_stamps_with_colnect(self, ocr_results: List[Dict], stamps_dir: str) -> List[Dict]:
        """
        Identify stamps using OCR text and Colnect API
        """
        identified_stamps = []
        
        for ocr_result in ocr_results:
            filename = ocr_result['filename']
            ocr_text = ocr_result['text']
            
            print(f"🔍 Identifying: {filename}")
            print(f"   OCR Text: '{ocr_text}'")
            
            # Skip if no OCR text
            if not ocr_text.strip():
                print(f"   ⚠️ No OCR text found, skipping...")
                continue
            
            # Try to identify using OCR text first
            colnect_result = self.stamp_identifier.enhance_ocr_results(ocr_text)
            
            # If OCR identification fails, try image-based identification
            if not colnect_result['success']:
                print(f"   🔄 OCR identification failed, trying image-based identification...")
                image_path = os.path.join(stamps_dir, filename)
                colnect_result = self.stamp_identifier.identify_stamp_by_image(image_path)
            
            # Compile stamp information
            stamp_info = {
                'filename': filename,
                'ocr_text': ocr_text,
                'colnect_data': colnect_result,
                'image_path': os.path.join(stamps_dir, filename)
            }
            
            if colnect_result['success']:
                print(f"   ✅ Identified: {colnect_result.get('best_match', ['Unknown'])[-1] if 'best_match' in colnect_result else 'Unknown'}")
            else:
                print(f"   ❌ Could not identify stamp")
            
            identified_stamps.append(stamp_info)
            
            # Rate limiting to be respectful to Colnect API
            time.sleep(1)
        
        return identified_stamps
    
    def _compile_results(self, identified_stamps: List[Dict]) -> Dict:
        """
        Compile final results with statistics
        """
        total_stamps = len(identified_stamps)
        identified_count = sum(1 for stamp in identified_stamps if stamp['colnect_data']['success'])
        unidentified_count = total_stamps - identified_count
        
        # Extract catalog information for identified stamps
        catalog_data = []
        for stamp in identified_stamps:
            if stamp['colnect_data']['success']:
                catalog_info = stamp['colnect_data'].get('catalog_info', {})
                if catalog_info:
                    item = catalog_info.get('item', {})
                    catalog_data.append({
                        'filename': stamp['filename'],
                        'ocr_text': stamp['ocr_text'],
                        'item_id': item.get('item_id', 'Unknown'),
                        'item_name': item.get('item_name', 'Unknown'),
                        'country': item.get('country', 'Unknown'),
                        'year': item.get('year', 'Unknown'),
                        'denomination': item.get('denomination', 'Unknown'),
                        'series': item.get('series', 'Unknown'),
                        'catalog_codes': item.get('catalog_codes', 'Unknown'),
                        'confidence': stamp['colnect_data'].get('search_confidence', {}).get('avg', 0)
                    })
        
        return {
            'summary': {
                'total_stamps': total_stamps,
                'identified': identified_count,
                'unidentified': unidentified_count,
                'success_rate': (identified_count / total_stamps * 100) if total_stamps > 0 else 0
            },
            'stamps': identified_stamps,
            'catalog_data': catalog_data
        }
    
    def save_results(self, results: Dict, output_file: str = "output/stamp_identification_results.xlsx"):
        """
        Save results to Excel file
        """
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        # Create summary sheet
        summary_data = [results['summary']]
        summary_df = pd.DataFrame(summary_data)
        
        # Create catalog data sheet
        catalog_df = pd.DataFrame(results['catalog_data'])
        
        # Create detailed results sheet
        detailed_results = []
        for stamp in results['stamps']:
            detailed_results.append({
                'filename': stamp['filename'],
                'ocr_text': stamp['ocr_text'],
                'identification_success': stamp['colnect_data']['success'],
                'error_message': stamp['colnect_data'].get('message', ''),
                'best_match': stamp['colnect_data'].get('best_match', ['Unknown'])[-1] if 'best_match' in stamp['colnect_data'] else 'Unknown'
            })
        detailed_df = pd.DataFrame(detailed_results)
        
        # Save to Excel with multiple sheets
        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
            catalog_df.to_excel(writer, sheet_name='Catalog Data', index=False)
            detailed_df.to_excel(writer, sheet_name='Detailed Results', index=False)
        
        print(f"📄 Results saved to: {output_file}")
    
    def print_summary(self, results: Dict):
        """
        Print a nice summary of the results
        """
        summary = results['summary']
        
        print("\n" + "="*50)
        print("📊 PROCESSING SUMMARY")
        print("="*50)
        print(f"Total stamps processed: {summary['total_stamps']}")
        print(f"Successfully identified: {summary['identified']}")
        print(f"Could not identify: {summary['unidentified']}")
        print(f"Success rate: {summary['success_rate']:.1f}%")
        print("="*50)
        
        if results['catalog_data']:
            print("\n🏆 IDENTIFIED STAMPS:")
            print("-"*50)
            for i, stamp in enumerate(results['catalog_data'][:5], 1):  # Show first 5
                print(f"{i}. {stamp['item_name']} ({stamp['country']}, {stamp['year']})")
                print(f"   Denomination: {stamp['denomination']}")
                print(f"   Confidence: {stamp['confidence']:.2f}")
                print()
            
            if len(results['catalog_data']) > 5:
                print(f"... and {len(results['catalog_data']) - 5} more stamps")


def main():
    """
    Example usage of the enhanced pipeline
    """
    # Initialize the pipeline
    pipeline = EnhancedStampPipeline()
    
    # Process a stamp sheet
    input_image = "input_images/sample_sheet.jpg"  # Your stamp sheet image
    output_dir = "processed_stamps"
    
    # Run the complete pipeline
    results = pipeline.process_stamp_sheet(input_image, output_dir)
    
    # Print summary
    pipeline.print_summary(results)
    
    # Save results to Excel
    pipeline.save_results(results)


if __name__ == "__main__":
    main() 