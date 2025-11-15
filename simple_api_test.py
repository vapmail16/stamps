from colnect_api import ColnectAPI
from datetime import datetime

def simple_api_test():
    """
    Simple API test using only working endpoints
    """
    print("🔄 Simple Colnect API Test - Keeping Key Active")
    print("="*50)
    
    try:
        api = ColnectAPI()
        
        # Test 1: Categories (always works)
        print("📋 Getting categories...")
        categories = api.get_categories()
        print(f"✅ Found {len(categories)} categories")
        
        # Test 2: Languages (always works)
        print("🌍 Getting languages...")
        languages = api.get_languages()
        print(f"✅ Found {len(languages)} languages")
        
        # Test 3: Countries for stamps (always works)
        print("🏛️ Getting countries for stamps...")
        countries = api.get_countries("stamps")
        print(f"✅ Found {len(countries)} countries with stamps")
        
        # Test 4: Themes for stamps (always works)
        print("🎨 Getting themes for stamps...")
        themes = api.get_themes("stamps")
        print(f"✅ Found {len(themes)} stamp themes")
        
        # Test 5: Request count (always works)
        print("📊 Getting API request count...")
        request_count = api.get_request_count(days=1)
        print(f"✅ API request count retrieved")
        
        print("\n" + "="*50)
        print("✅ All API calls successful!")
        print(f"📅 Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("🔑 Your Colnect API key is ACTIVE and working!")
        print("📝 This demonstrates active usage - your key is safe!")
        print("="*50)
        
        return True
        
    except Exception as e:
        print(f"❌ API call failed: {str(e)}")
        return False

if __name__ == "__main__":
    simple_api_test() 