from uuid import UUID
from typing import Literal

from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

from backend.agents.agent_state import AgentState
from backend.integrations.camera.service import CameraService
from backend.config.settings import settings


class CameraDecision(BaseModel):

    action: Literal[
        "list",
        "add",
        "get",
        "remove",
        "start_stream",
        "stop_stream",
        "status"
    ] = Field(
        description="Foydalanuvchi bajarmoqchi bo'lgan kamera amali"
    )

    camera_id: UUID | None = Field(
        default=None,
        description="Tanlangan kameraning ID raqami"
    )

    camera_name: str | None = Field(
        default=None,
        description="Kameraning nomi"
    )

    camera_type: Literal[
        "usb",
        "phone",
        "ip"
    ] | None = Field(
        default=None,
        description="Kamera turi: USB, telefon yoki IP kamera"
    )


class CameraAgent:

    def __init__(
        self,
        camera_service: CameraService
    ):

        self.camera_service = camera_service

        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0,
            api_key=settings.GROQ_API_TOKEN
        )

        self.camera_llm = self.llm.with_structured_output(
            CameraDecision
        )

    async def run(
        self,
        state: AgentState
    ):

        user_id = state["user_id"]

        try:

            cameras = await self.camera_service.get_user_cameras(
                user_id=user_id
            )

            cameras_context = [
                {
                    "id": camera["id"],
                    "name": camera["name"],
                    "camera_type": camera["camera_type"],
                    "status": camera["status"]
                }
                for camera in cameras
            ]

            system_message = SystemMessage(
                content=f"""
                Sen Diyorbek AI tizimining Camera Agentisan.

                Sening vazifang foydalanuvchining
                kameralarini boshqarish.

                Quyidagi amallarni bajarishing mumkin:

                1. list - kameralar ro'yxatini ko'rsatish.
                2. add - yangi kamera qo'shish.
                3. get - bitta kamera ma'lumotlarini olish.
                4. remove - kamerani o'chirish.
                5. start_stream - video oqimini boshlash.
                6. stop_stream - video oqimini to'xtatish.
                7. status - video oqimi holatini tekshirish.

                Foydalanuvchining mavjud kameralari:

                {cameras_context}

                Qoidalar:

                - Foydalanuvchi nima xohlayotganini aniqlagin.
                - Kamera qo'shishda uning nomi va turini aniqlagin.
                - Kamera turi faqat usb, phone yoki ip bo'lishi mumkin.
                - Mavjud kamera bilan ishlashda uning ID raqamini
                  yuqoridagi ro'yxatdan tanlagin.
                - ID raqamini o'zingdan to'qib chiqarma.
                - Foydalanuvchi kamerani nomi bilan aytsa,
                  ro'yxatdan mos kamerani tanlagin.
                - Agar bir nechta mos kamera bo'lsa,
                  kamera tanlashni foydalanuvchidan so'ragin.
                - Foydalanuvchi aytmagan ma'lumotlarni
                  o'zingdan to'qib chiqarma.
                - Agar foydalanuvchi kameralar ro'yxatini
                  so'rasa action = list bo'lsin.
                - Yangi kamera qo'shmoqchi bo'lsa action = add bo'lsin.
                - Video oqimini boshlamoqchi bo'lsa
                  action = start_stream bo'lsin.
                - Video oqimini to'xtatmoqchi bo'lsa
                  action = stop_stream bo'lsin.
                """
            )

            last_message = state["messages"][-1]

            human_message = HumanMessage(
                content=last_message.content
            )

            decision = await self.camera_llm.ainvoke([
                system_message,
                human_message
            ])

            result = await self.execute_action(
                decision=decision,
                user_id=user_id,
                cameras=cameras
            )

            return {
                "agent_result": result,
                "error": None
            }

        except Exception as error:

            return {
                "agent_result": (
                    "Kameralar bilan ishlashda xatolik yuz berdi."
                ),
                "error": str(error)
            }

    async def execute_action(
        self,
        decision: CameraDecision,
        user_id: UUID,
        cameras: list
    ):

        if decision.action == "list":

            if not cameras:
                return "Sizda hozircha ulangan kameralar mavjud emas."

            cameras_list = []

            for camera in cameras:

                cameras_list.append(
                    f"""
                    Kamera: {camera["name"]}
                    ID: {camera["id"]}
                    Turi: {camera["camera_type"]}
                    Holati: {camera["status"]}
                    """
                )

            return "\n".join(cameras_list)

        if decision.action == "add":

            if not decision.camera_name:
                return "Kamera nomini kiriting."

            if not decision.camera_type:
                return (
                    "Kamera turini aniqlashtiring: "
                    "USB, telefon yoki IP kamera."
                )

            camera = await self.camera_service.add_camera(
                user_id=user_id,
                name=decision.camera_name,
                camera_type=decision.camera_type
            )

            return (
                f"'{camera['name']}' nomli kamera "
                "tizimga muvaffaqiyatli qo'shildi."
            )

        selected_cameras = []

        if decision.camera_id:

            selected_cameras = [
                camera for camera in cameras
                if camera["id"] == str(decision.camera_id)
            ]

        elif decision.camera_name:

            selected_cameras = [
                camera for camera in cameras
                if camera["name"].casefold()
                == decision.camera_name.casefold()
            ]

        if not selected_cameras:
            return (
                "Kerakli kamera topilmadi. "
                "Avval kameralar ro'yxatini tekshiring."
            )

        if len(selected_cameras) > 1:
            return (
                "Bir nechta mos kamera topildi. "
                "Qaysi kamerani nazarda tutganingizni aniqlashtiring."
            )

        camera = selected_cameras[0]

        camera_id = UUID(camera["id"])

        if decision.action == "get":

            camera = await self.camera_service.get_camera(
                user_id=user_id,
                camera_id=camera_id
            )

            return (
                f"Kamera: {camera['name']}\n"
                f"Turi: {camera['camera_type']}\n"
                f"Holati: {camera['status']}\n"
                f"ID: {camera['id']}"
            )

        if decision.action == "remove":

            result = await self.camera_service.remove_camera(
                user_id=user_id,
                camera_id=camera_id
            )

            return result["message"]

        if decision.action == "start_stream":

            stream = await self.camera_service.start_stream(
                user_id=user_id,
                camera_id=camera_id
            )

            return (
                f"'{camera['name']}' kamerasi uchun "
                f"video oqimi yaratildi. Holati: {stream['status']}."
            )

        if decision.action == "stop_stream":

            stream = await self.camera_service.stop_stream(
                user_id=user_id,
                camera_id=camera_id
            )

            return (
                f"'{camera['name']}' kamerasining "
                f"video oqimi to'xtatildi."
            )

        if decision.action == "status":

            stream = await self.camera_service.get_stream(
                user_id=user_id,
                camera_id=camera_id
            )

            return (
                f"Kamera: {camera['name']}\n"
                f"Video oqimi holati: {stream['status']}\n"
                f"Oqim ID: {stream['id']}"
            )

        return "Noma'lum kamera amali."
