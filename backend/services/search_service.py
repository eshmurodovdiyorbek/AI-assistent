from tavily import TavilyClient
from backend.config.settings import settings


class SearchService:

    def __init__(self):

        self.client = TavilyClient(
            api_key=settings.TAVILY_API_KEY
        )

    def search(self, query: str, max_results: int = 5):

        if not query or not query.strip():
            raise ValueError("Qidiruv so'rovi bo'sh bo'lmasligi kerak.")

        response = self.client.search(
            query=query,
            max_results=max_results,
            search_depth="advanced",
            include_answer=True
        )

        return response
