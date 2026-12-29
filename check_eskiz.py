import asyncio

from backend.config.settings import settings
from backend.integrations.sms.client import SMSClient


async def main():

    if not settings.ESKIZ_EMAIL or not settings.ESKIZ_PASSWORD:
        print("Eskiz credentials topilmadi.")
        return

    client = SMSClient(
        email=settings.ESKIZ_EMAIL,
        password=settings.ESKIZ_PASSWORD,
        sender=settings.ESKIZ_SENDER
    )

    try:

        token = await client.authenticate()

        print("Eskiz API login: SUCCESS")
        print("Access token olindi:", bool(token))

    except Exception as error:

        print("Eskiz API login: FAILED")
        print("Xatolik turi:", type(error).__name__)
        print("Xatolik sababi:", str(error))

    finally:

        await client.close()


asyncio.run(main())