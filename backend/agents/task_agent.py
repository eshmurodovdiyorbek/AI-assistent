from uuid import UUID
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

from backend.config.settings import settings
from backend.agents.agent_state import AgentState
from backend.services.task_service import TaskService
from backend.schemas.task import (
    TaskCreateRequest,
    TaskUpdateRequest,
)


class TaskDecision(BaseModel):
    action: Literal[
        "create",
        "list",
        "get",
        "update",
        "complete",
        "delete",
    ] = Field(
        description="Foydalanuvchi bajarmoqchi bo'lgan vazifa amali"
    )

    task_id: UUID | None = Field(
        default=None,
        description="O'zgartiriladigan yoki topiladigan vazifaning ID raqami"
    )

    title: str | None = Field(
        default=None,
        description="Vazifaning nomi"
    )

    description: str | None = Field(
        default=None,
        description="Vazifaning tavsifi"
    )

    due_date: datetime | None = Field(
        default=None,
        description="Vazifaning muddati"
    )

    status: Literal[
        "all",
        "pending",
        "completed",
    ] = Field(
        default="all",
        description="Vazifalar ro'yxatining holati"
    )


class TaskAgent:

    def __init__(self, task_service: TaskService):

        self.task_service = task_service

        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0,
            api_key=settings.GROQ_API_TOKEN
        )

        self.task_llm = self.llm.with_structured_output(
            TaskDecision
        )

    def run(self, state: AgentState):

        user_id = state["user_id"]

        try:
            tasks = self.task_service.get_all_tasks(
                user_id=user_id
            )

            tasks_context = []

            for task in tasks:
                tasks_context.append(
                    {
                        "id": str(task.id),
                        "title": task.title,
                        "description": task.description,
                        "due_date": (
                            task.due_date.isoformat()
                            if task.due_date else None
                        ),
                        "is_completed": task.is_completed,
                    }
                )

            system_message = SystemMessage(
                content=f"""
                Sen Diyorbek AI tizimining Task Agentisan.

                Sening vazifang foydalanuvchining vazifalarini
                boshqarish.

                Quyidagi amallarni bajarishing mumkin:

                1. create - yangi vazifa yaratish.
                2. list - vazifalar ro'yxatini ko'rsatish.
                3. get - bitta vazifani ko'rsatish.
                4. update - vazifani yangilash.
                5. complete - vazifani bajarilgan deb belgilash.
                6. delete - vazifani o'chirish.

                Mavjud vazifalar:
                {tasks_context}

                Qoidalar:

                - Foydalanuvchi nima xohlayotganini aniqlagin.
                - Vazifa nomi, tavsifi va muddatini to'g'ri ajrat.
                - Mavjud vazifani o'zgartirishda uning ID raqamini tanla.
                - Foydalanuvchi vazifa yaratmoqchi bo'lsa,
                  action = create bo'lsin.
                - Agar foydalanuvchi faqat vazifalarni ko'rmoqchi bo'lsa,
                  action = list bo'lsin.
                - Bajarilgan vazifalarni so'rasa status = completed.
                - Bajarilmagan vazifalarni so'rasa status = pending.
                - Agar foydalanuvchi aniq bir vazifani so'rasa,
                  action = get bo'lsin.
                - Vazifa ma'lumotlarini o'zingdan to'qib chiqarma.
                """
            )

            last_message = state["messages"][-1]

            human_message = HumanMessage(
                content=last_message.content
            )

            decision = self.task_llm.invoke(
                [
                    system_message,
                    human_message,
                ]
            )

            result = self.execute_action(
                decision=decision,
                user_id=user_id,
                tasks=tasks,
            )

            return {
                "agent_result": result,
                "error": None,
            }

        except Exception as error:

            return {
                "agent_result": "Vazifalar bilan ishlashda xatolik yuz berdi.",
                "error": str(error),
            }

    def execute_action(
        self,
        decision: TaskDecision,
        user_id: UUID,
        tasks: list,
    ) -> str:

        if decision.action == "create":

            if not decision.title:
                return "Vazifa nomi ko'rsatilmagan."

            task_data = TaskCreateRequest(
                title=decision.title,
                description=decision.description,
                due_date=decision.due_date,
            )

            task = self.task_service.create_task(
                user_id=user_id,
                task_data=task_data,
            )

            return f"Vazifa yaratildi: {task.title}"

        if decision.action == "list":

            if decision.status == "pending":
                selected_tasks = [
                    task for task in tasks
                    if not task.is_completed
                ]

            elif decision.status == "completed":
                selected_tasks = [
                    task for task in tasks
                    if task.is_completed
                ]

            else:
                selected_tasks = tasks

            if not selected_tasks:
                return "Sizda hozircha bunday vazifalar yo'q."

            result = []

            for task in selected_tasks:
                status = (
                    "Bajarilgan"
                    if task.is_completed
                    else "Bajarilmagan"
                )

                result.append(
                    f"""
                    Vazifa: {task.title}
                    ID: {task.id}
                    Tavsif: {task.description or 'Mavjud emas'}
                    Muddat: {task.due_date or 'Belgilanmagan'}
                    Holati: {status}
                    """
                )

            return "\n".join(result)

        if decision.action in [
            "get",
            "update",
            "complete",
            "delete",
        ]:

            if decision.task_id is None:
                return "Qaysi vazifa ekanligini aniqlash uchun vazifa ID raqami kerak."

            task = next(
                (
                    task for task in tasks
                    if task.id == decision.task_id
                ),
                None,
            )

            if task is None:
                return "Bu vazifa topilmadi yoki sizga tegishli emas."

            if decision.action == "get":

                return (
                    f"Vazifa: {task.title}\n"
                    f"Tavsif: {task.description or 'Mavjud emas'}\n"
                    f"Muddat: {task.due_date or 'Belgilanmagan'}\n"
                    f"Bajarilgan: {task.is_completed}"
                )

            if decision.action == "update":

                update_data = {}

                if decision.title is not None:
                    update_data["title"] = decision.title

                if decision.description is not None:
                    update_data["description"] = decision.description

                if decision.due_date is not None:
                    update_data["due_date"] = decision.due_date

                if not update_data:
                    return "O'zgartirish uchun yangi ma'lumot berilmadi."

                validated_data = TaskUpdateRequest(
                    **update_data
                )

                updated_task = self.task_service.update_task(
                    task_id=decision.task_id,
                    user_id=user_id,
                    update_data=validated_data,
                )

                return f"Vazifa yangilandi: {updated_task.title}"

            if decision.action == "complete":

                completed_task = self.task_service.complete_task(
                    task_id=decision.task_id,
                    user_id=user_id,
                )

                return f"Vazifa bajarildi: {completed_task.title}"

            if decision.action == "delete":

                self.task_service.delete_task(
                    task_id=decision.task_id,
                    user_id=user_id,
                )

                return f"Vazifa o'chirildi: {task.title}"

        return "Bu vazifa amalini bajara olmadim."
