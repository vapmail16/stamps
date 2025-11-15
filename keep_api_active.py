from colnect_api import ColnectAPI
import time
import json
from datetime import datetime

def keep_api_active():
    """
    Make API calls to keep the Colnect API key active
    """
    print("🔄 Making Colnect API calls to keep key active...")
    print("="*50)
    
    try:
        api = ColnectAPI()
        
        # Test 1: Get categories (basic call)
        print("📋 Test 1: Getting categories...")
        categories = api.get_categories()
        print(f"✅ Found {len(categories)} categories")
        print(f"   Sample categories: {categories[:5]}")
        
        # Test 2: Get languages (basic call)
        print("\n🌍 Test 2: Getting languages...")
        languages = api.get_languages()
        print(f"✅ Found {len(languages)} languages")
        print(f"   Sample languages: {list(languages.items())[:3]}")
        
        # Test 3: Get countries for stamps (category-specific call)
        print("\n🏛️ Test 3: Getting countries for stamps...")
        countries = api.get_countries("stamps")
        print(f"✅ Found {len(countries)} countries with stamps")
        if countries:
            print(f"   Sample countries: {[c[1] for c in countries[:3]]}")
        
        # Test 4: Get themes for stamps (category-specific call)
        print("\n🎨 Test 4: Getting themes for stamps...")
        themes = api.get_themes("stamps")
        print(f"✅ Found {len(themes)} stamp themes")
        if themes:
            print(f"   Sample themes: {[t[1] for t in themes[:3]]}")
        
        # Test 5: Get request count (shows API usage)
        print("\n📊 Test 5: Getting API request count...")
        request_count = api.get_request_count(days=1)
        print(f"✅ API request count for today: {request_count}")
        
        # Test 6: Search for a common stamp (demonstrates search functionality)
        print("\n🔍 Test 6: Searching for 'Queen Victoria' stamps...")
        search_results = api.search_items("Queen Victoria", "stamps", page=1)
        print(f"✅ Search results: {search_results.get('total_items', 0)} items found")
        if search_results.get('items'):
            print(f"   Sample result: {search_results['items'][0][-1] if search_results['items'] else 'None'}")
        
        print("\n" + "="*50)
        print("✅ All API calls successful!")
        print(f"📅 Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("🔑 Your Colnect API key is active and working!")
        print("="*50)
        
        return True
        
    except Exception as e:
        print(f"❌ API call failed: {str(e)}")
        print("🔧 Please check your API credentials in .env file")
        return False

def test_specific_endpoints():
    """
    Test specific endpoints that might be useful for your stamp project
    """
    print("\n🧪 Testing specific endpoints for stamp project...")
    print("="*50)
    
    try:
        api = ColnectAPI()
        
        # Test stamp-specific endpoints
        print("📮 Testing stamp-specific endpoints...")
        
        # Get fields available for stamps
        print("📋 Getting stamp fields...")
        fields = api.get_fields("stamps")
        print(f"✅ Stamp fields: {fields[:10]}...")  # Show first 10 fields
        
        # Get catalogs for stamps
        print("\n📚 Getting stamp catalogs...")
        catalogs = api.get_catalogs("stamps")
        print(f"✅ Found {len(catalogs)} stamp catalogs")
        if catalogs:
            print(f"   Sample catalogs: {[c[1] for c in catalogs[:3]]}")
        
        # Test with a specific country (e.g., Great Britain)
        print("\n🇬🇧 Testing with Great Britain stamps...")
        # First get country ID for Great Britain
        countries = api.get_countries("stamps")
        gb_country = None
        for country in countries:
            if "britain" in country[1].lower() or "united kingdom" in country[1].lower():
                gb_country = country
                break
        
        if gb_country:
            print(f"   Found Great Britain: {gb_country[1]} (ID: {gb_country[0]})")
            
            # Get producers (countries) for Great Britain
            producers = api.get_producers(country_id=gb_country[0], category="stamps")
            print(f"   Found {len(producers)} producers/series for GB")
            
            if producers:
                # Get years for the first producer
                years = api.get_years(producers[0][0], "stamps")
                print(f"   Years available: {[y[0] for y in years[:5]]}...")
        
        print("\n✅ Specific endpoint tests completed!")
        
    except Exception as e:
        print(f"❌ Specific endpoint test failed: {str(e)}")

if __name__ == "__main__":
    # Keep API active with basic calls
    success = keep_api_active()
    
    if success:
        # Test additional endpoints
        test_specific_endpoints()
        
        print("\n🎉 API activity demonstration complete!")
        print("📝 This should help keep your API key active.")
        print("💡 Consider running this script weekly to maintain activity.")
    else:
        print("\n❌ Please fix API credentials before running again.") 