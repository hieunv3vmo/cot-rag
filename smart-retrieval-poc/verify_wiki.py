from services.wikipedia_service import WikipediaService

def test_wiki():
    service = WikipediaService()
    
    print("Searching for 'Apple Inc.'...")
    titles = service.search_titles("Apple Inc.")
    print(f"Found titles: {titles}")
    
    if titles:
        first_title = titles[0]
        print(f"Getting content for '{first_title}'...")
        content = service.get_page_content(first_title)
        if content:
            print(f"Content preview: {content[:200]}...")
        else:
            print("No content found.")

if __name__ == "__main__":
    test_wiki()
