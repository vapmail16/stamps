from colnect_api import ColnectAPI

if __name__ == "__main__":
    api = ColnectAPI()
    print("Testing Colnect API connection...")
    try:
        categories = api.get_categories()
        print("Categories:", categories)
        languages = api.get_languages()
        print("Languages:", languages)
        print("Colnect API connection successful!")
    except Exception as e:
        print("Colnect API connection failed:", e) 