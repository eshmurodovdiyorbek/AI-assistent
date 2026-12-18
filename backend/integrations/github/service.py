
from backend.integrations.github.client import GitHubClient


class GitHubService:

    def __init__(self, client: GitHubClient):
        self.client = client

    async def get_user(self) -> dict:
        return await self.client.get_user()

    async def get_repositories(
        self,
        page: int = 1,
        per_page: int = 30,
        sort: str = "updated"
    ) -> list:
        return await self.client.get_repositories(
            page=page,
            per_page=per_page,
            sort=sort
        )

    async def get_repository(
        self,
        owner: str,
        repo: str
    ) -> dict:
        if not owner or not repo:
            raise ValueError("Repository egasi va nomi kerak.")

        return await self.client.get_repository(
            owner=owner,
            repo=repo
        )

    async def get_issues(
        self,
        owner: str,
        repo: str,
        state: str = "open",
        page: int = 1,
        per_page: int = 30
    ) -> list:
        if not owner or not repo:
            raise ValueError("Repository egasi va nomi kerak.")

        return await self.client.get_issues(
            owner=owner,
            repo=repo,
            state=state,
            page=page,
            per_page=per_page
        )

    async def get_commits(
        self,
        owner: str,
        repo: str,
        sha: str | None = None,
        page: int = 1,
        per_page: int = 30
    ) -> list:
        if not owner or not repo:
            raise ValueError("Repository egasi va nomi kerak.")

        return await self.client.get_commits(
            owner=owner,
            repo=repo,
            sha=sha,
            page=page,
            per_page=per_page
        )

    async def create_issue(
        self,
        owner: str,
        repo: str,
        title: str,
        body: str | None = None,
        labels: list[str] | None = None
    ) -> dict:
        if not owner or not repo:
            raise ValueError("Repository egasi va nomi kerak.")

        if not title or not title.strip():
            raise ValueError("Issue sarlavhasi bo'sh bo'lishi mumkin emas.")

        return await self.client.create_issue(
            owner=owner,
            repo=repo,
            title=title,
            body=body,
            labels=labels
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

        return await self.client.create_repository(
            name=name,
            description=description,
            private=private,
            auto_init=auto_init
        )

    async def get_pull_requests(
        self,
        owner: str,
        repo: str,
        state: str = "open",
        page: int = 1,
        per_page: int = 30
    ) -> list:
        if not owner or not repo:
            raise ValueError("Repository egasi va nomi kerak.")

        return await self.client.get_pull_requests(
            owner=owner,
            repo=repo,
            state=state,
            page=page,
            per_page=per_page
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
        if not owner or not repo:
            raise ValueError("Repository egasi va nomi kerak.")

        if not title or not title.strip():
            raise ValueError("Pull Request sarlavhasi bo'sh bo'lishi mumkin.")

        if not head or not base:
            raise ValueError("Head va base branch ko'rsatilishi kerak.")

        return await self.client.create_pull_request(
            owner=owner,
            repo=repo,
            title=title,
            head=head,
            base=base,
            body=body
        )

    async def close(self):
        await self.client.close()
