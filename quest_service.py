from dataclasses import dataclass, field
from typing import Literal

APP_STATUS = Literal["PENDING", "ACCEPTED", "REJECTED"]
QUEST_STATUS = Literal["OPEN", "IN_PROGRESS", "IN_REVIEW", "COMPLETED", "CANCELLED"]

@dataclass
class Application:
    app_id: int
    applicant_id: int
    message: str
    status: str = "PENDING"


@dataclass
class Quest:
    quest_id: int
    author_id: int
    title: str
    status: str = "OPEN"
    executor_id: int | None = None
    applications: list[Application] = field(default_factory= list)


def get_quest_applications(quest: Quest, requester_id: int) -> list[Application]:
    """Повертає список заявок на квест. Доступно лише автору квесту (AC #1)."""
    if requester_id != quest.author_id:
        raise PermissionError("Переглядати заявки може лише автор квесту.")
    return list(quest.applications)


def select_executor(quest: Quest, author_id: int, application_id: int) -> Quest:
    """
    Приймає обрану заявку, відхиляє решту та переводить квест у статус IN_PROGRESS (AC #2, #3, #4).
    """
    if author_id != quest.author_id:
        raise PermissionError("Обирати виконавця може лише автор квесту.")

    if quest.status != "OPEN":
        raise ValueError(f"Неможливо обрати виконавця для квесту у статусі '{quest.status}'.")

    target_app = next((app for app in quest.applications if app.app_id == application_id), None)
    if target_app is None:
        raise ValueError(f"Заявку з ID {application_id} не знайдено.")

    if target_app.applicant_id == quest.author_id:
        raise ValueError("Автор не може прийняти власну заявку на власний квест.")

    for app in quest.applications:
        if app.app_id == application_id:
            app.status = "ACCEPTED"
        else:
            app.status = "REJECTED"

    quest.executor_id = target_app.applicant_id
    quest.status = "IN_PROGRESS"
    return quest