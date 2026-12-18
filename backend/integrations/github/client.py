import httpx
from typing import Any

BASE_URL = "https://api.github.com"


class GitHubClient:

    BASE_URL = "https://api.github.com"

    def __init__(self, access_token: str):

        if not access_token:
            raise ValueError("GitHub access token mavjud emas.")

        self.access_token = access_token

        self.headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"
        }

        self.client = httpx.AsyncClient(
            base_url=self.BASE_URL,
            headers=self.headers,
            timeout=30.0
        )

    async def _request(
            self,
            method: str,
            endpoint: str,
            params: dict | None = None,
            data: dict | None = None
    ) -> dict | list:

        try:
            response = await self.client.request(
                method=method,
                url=endpoint,
                params=params,
                json=data
            )

            response.raise_for_status()

            if response.status_code == 204:
                return {}
            return response.json()

        except httpx.HTTPStatusError as error:
            raise RuntimeError(
                f"GitHub API xatosi: {error.response.status_code} - {error.response.text}"
            ) from error

        except httpx.HTTPError as error:
            raise RuntimeError(
                f"GitHub bilan aloqa xatosi: {error}"
            ) from error

    async def get_user(self) -> dict:
        """
        GitHub user profilini olish
        """

        return await self._request(
            method="GET",
            endpoint="/user"
        )

    async def get_repositories(
            self,
            page: int = 1,
            per_page: int = 30,
            sort: str = "updated"
    ) -> list:

        return await self._request(
            method="GET",
            endpoint="/user/repos",
            params={
                "page": page,
                "per_page": per_page,
                "sort": sort,
                "affiliation": "owner,collaborator,organization_member"
            }
        )

    async def  get_repository(self,owner: str, repo: str) -> dict:
        return await self._request(
            method="GET",
            endpoint=f"/repos/{owner}/{repo}"
        )

    async def get_issues(self,owner: str, repo: str,state: str = "open", page: int = 1,per_page: int = 30) -> list:
        return await self._request(
            method="GET",
            endpoint=f"/repos/{owner}/{repo}/issues",
            params={
                "state": state,
                "page": page,
                "per_page": per_page,
            }
        )

    async def get_commits(self,owner: str, repo: str, sha: str | None = None, page: int = 1,per_page: int = 30) -> list:
        return await self._request(
            method="GET",
            endpoint=f"/repos/{owner}/{repo}/commits",
            params={
                "sha": sha,
                "page": page,
                "per_page": per_page,
            }
        )

    async def create_issue(
            self,
            owner: str,
            repo: str,
            title: str,
            body: str | None = None,
            labels: list[str] | None = None
    ) -> dict:
        if not title or not title.strip():
            raise ValueError("Issue sarlavhasi bo'sh bo'lishi mumkin emas.")

        data = {
            "title": title,
            "body": body,
            "labels": labels or []
        }

        return await self._request(
            method="POST",
            endpoint=f"/repos/{owner}/{repo}/issues",
            data=data
        )

    async def create_repository(
            self,
            name: str,
            description: str | None = None,
            private: bool = False,
            auto_init: bool = True
    ) -> dict:
        if not name or not name.strip():
            raise ValueError("Repository nomi bo'sh bo'lishi mumkin emas.")

        data = {
            "name": name,
            "description": description,
            "private": private,
            "auto_init": auto_init
        }

        return await self._request(
            method="POST",
            endpoint="/user/repos",
            data=data
        )

    async def get_pull_requests(
            self,
            owner: str,
            repo: str,
            state: str = "open",
            page: int = 1,
            per_page: int = 30
    ) -> list:
        return await self._request(
            method="GET",
            endpoint=f"/repos/{owner}/{repo}/pulls",
            params={
                "state": state,
                "page": page,
                "per_page": per_page
            }
        )

    async def create_pull_request(
            self,
            owner: str,
            repo: str,
            title: str,
            head: str,
            base: str,
            body: str | None = None
    ) -> dict:
        if not title or not title.strip():
            raise ValueError("Pull Request sarlavhasi bo'sh bo'lishi mumkin.")

        if not head or not base:
            raise ValueError("Head va base branch ko'rsatilishi kerak.")

        data = {
            "title": title,
            "head": head,
            "base": base,
            "body": body
        }

        return await self._request(
            method="POST",
            endpoint=f"/repos/{owner}/{repo}/pulls",
            data=data
        )

    async def close(self):
        await self.client.aclose()
