import wikipedia

class WikipediaService:
    def __init__(self):
        # Set language to english
        wikipedia.set_lang("en")

    def search_titles(self, query: str, limit: int = 5) -> list[str]:
        """Search Wikipedia for titles matching the query."""
        try:
            results = wikipedia.search(query, results=limit)
            return results
        except Exception as e:
            print(f"Error searching for '{query}': {e}")
            return []

    def get_page_content(self, title: str) -> dict | None:
        """Get the content of a Wikipedia page. Returns dict with content/disambiguation info."""
        try:
            # auto_suggest=False to prevent random redirections
            page = wikipedia.page(title, auto_suggest=False)
            return {"type": "content", "content": page.content}
        except wikipedia.exceptions.DisambiguationError as e:
            print(f"Disambiguation error for '{title}': {e.options}")
            return {"type": "disambiguation", "options": e.options[:5]} # Top 5 options
        except wikipedia.exceptions.PageError:
            print(f"Page '{title}' not found.")
            return None
        except Exception as e:
            print(f"Error getting content for '{title}': {e}")
            return None
