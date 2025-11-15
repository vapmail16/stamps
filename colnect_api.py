import requests
import hmac
import hashlib
import time
import json
import os
from typing import Dict, List, Optional, Union
from dotenv import load_dotenv
import base64
from PIL import Image
import io

# Load environment variables
load_dotenv()

class ColnectAPI:
    """
    Colnect API Client for stamp identification and cataloging
    """
    
    def __init__(self, app_id: str = None, app_secret: str = None):
        self.base_url = "https://api.colnect.net"
        self.app_id = app_id or os.getenv("COLNECT_APP_ID")
        self.app_secret = app_secret or os.getenv("COLNECT_APP_SECRET")
        self.user_agent = "StampCollector/1.0.0"
        
        if not self.app_id or not self.app_secret:
            raise ValueError("Colnect API credentials not found. Set COLNECT_APP_ID and COLNECT_APP_SECRET environment variables.")
    
    def _generate_hash(self, url_path: str, timestamp: int) -> str:
        """Generate API hash for authentication"""
        message = f"{url_path}>|<{timestamp}"
        return hmac.new(
            self.app_secret.encode('utf-8'),
            message.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
    
    def _make_request(self, endpoint: str, params: Dict = None) -> Dict:
        """Make authenticated request to Colnect API"""
        timestamp = int(time.time())
        url_path = f"/en/api/{self.app_id}/{endpoint}"
        
        headers = {
            'User-Agent': self.user_agent,
            'Capi-Timestamp': str(timestamp),
            'Capi-Hash': self._generate_hash(url_path, timestamp)
        }
        
        url = f"{self.base_url}{url_path}"
        response = requests.get(url, headers=headers, params=params)
        
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"API request failed: {response.status_code} - {response.text}")
    
    def get_categories(self) -> List[str]:
        """Get list of available categories"""
        return self._make_request("categories")
    
    def get_languages(self) -> Dict[str, str]:
        """Get list of available languages"""
        return self._make_request("languages")
    
    def get_countries(self, category: str = "stamps") -> List[Dict]:
        """Get list of countries for a category"""
        return self._make_request(f"countries/cat/{category}")
    
    def get_producers(self, country_id: int = None, category: str = "stamps") -> List[Dict]:
        """Get list of producers for a category and country"""
        endpoint = f"producers/cat/{category}"
        if country_id:
            endpoint += f"/country/{country_id}"
        return self._make_request(endpoint)
    
    def get_series(self, producer_id: int, category: str = "stamps") -> List[Dict]:
        """Get list of series for a producer"""
        return self._make_request(f"series/cat/{category}/producer/{producer_id}")
    
    def get_years(self, producer_id: int, category: str = "stamps") -> List[Dict]:
        """Get list of years for a producer"""
        return self._make_request(f"years/cat/{category}/producer/{producer_id}")
    
    def get_themes(self, category: str = "stamps") -> List[Dict]:
        """Get list of themes for a category"""
        return self._make_request(f"themes/cat/{category}")
    
    def get_catalogs(self, category: str = "stamps") -> List[Dict]:
        """Get list of catalogs for a category"""
        return self._make_request(f"catalogs/cat/{category}")
    
    def get_fields(self, category: str = "stamps") -> List[str]:
        """Get available fields for a category"""
        return self._make_request(f"fields/cat/{category}")
    
    def get_item_details(self, item_ids: Union[int, List[int]], category: str = "stamps") -> List[Dict]:
        """Get detailed information for specific items"""
        if isinstance(item_ids, list):
            item_ids = ','.join(map(str, item_ids))
        return self._make_request(f"item/cat/{category}/id/{item_ids}")
    
    def search_items(self, query: str, category: str = "stamps", page: int = 1) -> Dict:
        """Search for items by query"""
        return self._make_request(f"search/collectibles/{category}/q/{query}/page/{page}")
    
    def search_by_image(self, image_path: str, category: str = "stamps") -> Dict:
        """Search for items by image (requires payment)"""
        timestamp = int(time.time())
        url_path = f"/en/api/{self.app_id}/image_search"
        
        headers = {
            'User-Agent': self.user_agent,
            'Capi-Timestamp': str(timestamp),
            'Capi-Hash': self._generate_hash(url_path, timestamp)
        }
        
        # Prepare image data
        with open(image_path, 'rb') as f:
            image_data = f.read()
        
        # Convert to base64
        image_base64 = base64.b64encode(image_data).decode('utf-8')
        
        data = {
            'picture_base64': image_base64
        }
        
        url = f"{self.base_url}{url_path}"
        response = requests.post(url, headers=headers, data=data)
        
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Image search failed: {response.status_code} - {response.text}")
    
    def get_market_prices(self, item_ids: List[int], category: str = "stamps", days: int = 30) -> Dict:
        """Get market prices for items"""
        item_ids_str = ','.join(map(str, item_ids))
        return self._make_request(f"market_prices/cat/{category}/ids/{item_ids_str}/days/{days}")
    
    def get_item_sales(self, item_id: int, category: str = "stamps", max_sales: int = 10) -> Dict:
        """Get sales information for an item"""
        return self._make_request(f"item_sales/cat/{category}/item_id/{item_id}/max_sales/{max_sales}")
    
    def translate_phrases(self, phrases: List[str]) -> Dict[str, str]:
        """Translate phrases to different languages"""
        timestamp = int(time.time())
        url_path = f"/en/api/{self.app_id}/translate_phrases"
        
        headers = {
            'User-Agent': self.user_agent,
            'Capi-Timestamp': str(timestamp),
            'Capi-Hash': self._generate_hash(url_path, timestamp),
            'Content-Type': 'application/json'
        }
        
        data = json.dumps({'phrases': phrases})
        url = f"{self.base_url}{url_path}"
        
        response = requests.post(url, headers=headers, data=data)
        
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Translation failed: {response.status_code} - {response.text}")
    
    def get_country_flags(self, country_ids: List[int]) -> Dict[int, int]:
        """Get flag IDs for countries"""
        ids_str = ','.join(map(str, country_ids))
        return self._make_request(f"country_flag/ids/{ids_str}")
    
    def get_request_count(self, days: int = 1) -> List[Dict]:
        """Get API request count for the current app"""
        return self._make_request(f"request_count/days/{days}")


class StampIdentifier:
    """
    High-level stamp identification and cataloging interface
    """
    
    def __init__(self):
        self.api = ColnectAPI()
    
    def identify_stamp_by_image(self, image_path: str) -> Dict:
        """
        Identify a stamp using image search
        Returns detailed information about the stamp
        """
        try:
            # Search by image
            search_result = self.api.search_by_image(image_path, "stamps")
            
            if not search_result.get('success'):
                return {
                    'success': False,
                    'error': search_result.get('code', 'Unknown error'),
                    'message': 'Image search failed'
                }
            
            # Get best matches
            best_matches = search_result.get('data', {}).get('best_matches', [])
            
            if not best_matches:
                return {
                    'success': False,
                    'message': 'No matches found for this image'
                }
            
            # Get details for the best match
            best_match = best_matches[0]
            item_id = best_match.get('c_id')
            
            if item_id:
                item_details = self.api.get_item_details("stamps", item_id)
                if item_details:
                    return {
                        'success': True,
                        'item_details': item_details[0],
                        'search_confidence': best_match,
                        'all_matches': best_matches
                    }
            
            return {
                'success': False,
                'message': 'Could not retrieve item details'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': 'Failed to identify stamp'
            }
    
    def search_stamp_by_text(self, query: str) -> Dict:
        """
        Search for stamps using text query
        """
        try:
            search_result = self.api.search_items(query, "stamps")
            return {
                'success': True,
                'results': search_result
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': 'Failed to search stamps'
            }
    
    def get_stamp_catalog_info(self, item_id: int) -> Dict:
        """
        Get comprehensive catalog information for a stamp
        """
        try:
            # Get item details
            item_details = self.api.get_item_details("stamps", item_id)
            
            if not item_details:
                return {
                    'success': False,
                    'message': 'Item not found'
                }
            
            item = item_details[0]
            
            # Get additional information
            catalog_info = {
                'item': item,
                'market_data': None,
                'sales_data': None
            }
            
            # Try to get market prices
            try:
                market_prices = self.api.get_market_prices("stamps", [item_id], days=30)
                catalog_info['market_data'] = market_prices
            except:
                pass
            
            # Try to get sales data
            try:
                sales_data = self.api.get_item_sales("stamps", item_id, max_sales=5)
                catalog_info['sales_data'] = sales_data
            except:
                pass
            
            return {
                'success': True,
                'catalog_info': catalog_info
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': 'Failed to get catalog information'
            }
    
    def enhance_ocr_results(self, ocr_text: str) -> Dict:
        """
        Enhance OCR results using Colnect data
        """
        try:
            # Search for the OCR text
            search_result = self.search_stamp_by_text(ocr_text)
            
            if not search_result['success']:
                return {
                    'success': False,
                    'message': 'Failed to search OCR text'
                }
            
            # Get the best match
            items = search_result['results'].get('items', [])
            
            if not items:
                return {
                    'success': False,
                    'message': 'No matches found for OCR text'
                }
            
            # Get details for the best match
            best_item = items[0]
            item_id = best_item[0]  # First element is item_id
            
            catalog_info = self.get_stamp_catalog_info(item_id)
            
            return {
                'success': True,
                'ocr_text': ocr_text,
                'best_match': best_item,
                'catalog_info': catalog_info.get('catalog_info') if catalog_info['success'] else None,
                'all_matches': items[:5]  # Top 5 matches
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': 'Failed to enhance OCR results'
            }


# Utility functions for image processing
def get_image_url(picture_id: int, item_name: str, size: str = 'f') -> str:
    """
    Generate image URL from picture ID and item name
    size: 'f' for full size, 't' for thumbnail
    """
    # Break picture_id by thousands separator
    id_str = str(picture_id)
    if len(id_str) > 3:
        separator_pos = len(id_str) - 3
        path_part = f"{id_str[:separator_pos]}/{id_str[separator_pos:]}"
    else:
        path_part = f"0/{id_str}"
    
    # URLize the item name
    urlized_name = item_name.replace(' ', '_').replace('.', '').replace(',', '')
    urlized_name = ''.join(c for c in urlized_name if c.isalnum() or c == '_')
    
    return f"https://i.colnect.net/images/{size}/{path_part}/{urlized_name}.jpg"


def get_flag_url(flag_id: int) -> str:
    """Generate flag URL from flag ID"""
    return f"https://i.colnect.net/flag/32/{flag_id}-country.png" 