import pytest

from quest_service import Application, Quest, get_quest_applications, select_executor


@pytest.fixture
def sample_quest() -> Quest:
    return Quest(
        quest_id= 101,
        author_id= 1,
        title="Розробити парсер логів на Python",
        applications=[
            Application(app_id= 10, applicant_id= 2, message="Маю досвід з regex та asyncio"),
            Application(app_id= 11, applicant_id= 3, message="Готовий виконати за 2 дні"),
            Application(app_id= 12, applicant_id= 4, message="Мій профіль: github.com/dev4"),
        ],
    )


def test_author_can_view_applications(sample_quest: Quest):
    """AC #1: Автор може переглядати заявки на власний квест."""
    apps = get_quest_applications(sample_quest, requester_id= 1)
    assert len(apps) == 3
    assert [a.app_id for a in apps] == [10, 11, 12]


def test_non_author_cannot_view_applications(sample_quest: Quest):
    """Некоректні дані: сторонній користувач не має доступу до списку заявок."""
    with pytest.raises(PermissionError, match="лише автор"):
        get_quest_applications(sample_quest, requester_id= 2)


def test_select_executor_accepts_one_and_rejects_others(sample_quest: Quest):
    """AC #2 та #3: Прийняття однієї заявки відхиляє інші та змінює статус квесту на IN_PROGRESS."""
    updated = select_executor(sample_quest, author_id= 1, application_id= 11)

    assert updated.status == "IN_PROGRESS"
    assert updated.executor_id == 3

    statuses = {app.app_id: app.status for app in updated.applications}
    assert statuses == {
        10: "REJECTED",
        11: "ACCEPTED",
        12: "REJECTED",
    }


def test_select_single_application_boundary():
    """Граничний випадок: квест має лише одну заявку."""
    quest = Quest(
        quest_id= 102,
        author_id= 1,
        title="Фікс верстки картки",
        applications=[Application(app_id= 20, applicant_id= 5, message="Зроблю сьогодні")],
    )
    updated = select_executor(quest, author_id= 1, application_id= 20)
    assert updated.status == "IN_PROGRESS"
    assert updated.applications[0].status == "ACCEPTED"


def test_author_cannot_accept_own_application():
    """AC #4: Заборона прийняття власної заявки на власний квест."""
    quest = Quest(
        quest_id= 103,
        author_id= 1,
        title="Тестовий квест",
        applications=[Application(app_id= 30, applicant_id= 1, message="Подаюся сам до себе")],
    )
    with pytest.raises(ValueError, match="власну заявку"):
        select_executor(quest, author_id= 1, application_id= 30)


def test_cannot_select_executor_for_non_open_quest(sample_quest: Quest):
    """Граничний/некоректний випадок: квест уже перебуває у статусі IN_PROGRESS."""
    select_executor(sample_quest, author_id= 1, application_id= 10)

    with pytest.raises(ValueError, match="у статусі 'IN_PROGRESS'"):
        select_executor(sample_quest, author_id= 1, application_id= 11)


def test_select_nonexistent_application_raises_error(sample_quest: Quest):
    """Некоректні дані: передано неіснуючий ID заявки."""
    with pytest.raises(ValueError, match="не знайдено"):
        select_executor(sample_quest, author_id= 1, application_id= 999)