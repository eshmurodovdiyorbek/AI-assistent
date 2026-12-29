import asyncio

from backend.config.settings import settings
from backend.integrations.sms.client import SMSClient


async def main():

    client = SMSClient(
        email=settings.ESKIZ_EMAIL,
        password=settings.ESKIZ_PASSWORD,
        sender=settings.ESKIZ_SENDER
    )

    try:
        await client.authenticate()

        print("Eskiz API login: SUCCESS")

        result = await client.send_sms(
            mobile_phone="+998938348588",  # O'z raqamingizni yozing
            message="Bu Eskiz dan test"
        )

        print("SMS yuborish: SUCCESS")
        print("Eskiz javobi:", result)

    except Exception as error:

        print("SMS yuborish: FAILED")
        print("Xatolik turi:", type(error).__name__)
        print("Xatolik sababi:", str(error))

    finally:
        await client.close()


asyncio.run(main())