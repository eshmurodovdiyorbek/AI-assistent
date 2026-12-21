from backend.integrations.linkedin.client import LinkedInClient

class LinkedInService:

    def __init__(self,client:LinkedInClient):
        self.client = client

    async def get_profile(self) -> dict:
        return await self.client.get_profile()

    async def create_posts(self,person_id: str,text: str) -> dict:
        if not person_id or not person_id.strip():
            raise ValueError("Linkedin user ID kerak.")

        if not text or not text.strip():
            raise ValueError("Post matni bo`sh bo`lishimi mumkin emas.")

        return await self.client.create_post(
            person_id=person_id,
            text=text,
        )

    async def get_posts(self,post_id: str) -> dict:

        if not post_id or not post_id.strip():
            raise ValueError("Linkedin post ID kerak.")

        return await self.client.get_posts(
            post_id=post_id
        )

    async def delete_post(self,post_id: str) -> dict:
        if not post_id or not post_id.strip():
            raise ValueError("O`chiriladigan post ID kerak.")

        return await self.client.delete_post(
            post_id=post_id
        )

    async def close(self):
        await self.client.close()
