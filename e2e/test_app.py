import datetime

import pytest
from playwright.sync_api import Page, expect
from pytest_playwright import CreateContextCallback


def add_transaction(page: Page, kind: str, amount: str, description: str) -> None:
    page.get_by_label("Kind").select_option(kind)
    page.get_by_label("Amount").fill(amount)
    page.get_by_label("Description").fill(description)
    page.get_by_role("button", name="Save").click()


def expect_total(page: Page, label: str, value: str) -> None:
    box = page.locator("dl > div").filter(has_text=label)
    expect(box).to_contain_text(value)


def test_opens_with_no_transactions(page: Page) -> None:
    page.goto("/")
    expect(page.get_by_text("No transactions this month.")).to_be_visible()


def test_add_edit_and_delete(page: Page) -> None:
    # 2002-06-30: Brazil wins its fifth World Cup.
    page.clock.set_fixed_time(datetime.datetime(2002, 6, 30, 12))
    page.goto("/")
    salary = page.get_by_role("row", name="Salary")
    rent = page.get_by_role("row", name="Rent")

    add_transaction(page, "income", "500000", "Salary")
    expect(salary).to_contain_text("R$ 5.000,00")
    add_transaction(page, "expense", "120000", "Rent")
    expect(rent).to_contain_text("R$ 1.200,00")
    expect_total(page, "Income", "R$ 5.000,00")
    expect_total(page, "Expenses", "R$ 1.200,00")
    expect_total(page, "Balance", "R$ 3.800,00")

    # Still there after reloading, so it is in the database.
    page.reload()
    expect(rent).to_contain_text("R$ 1.200,00")

    rent.get_by_role("button", name="Edit").click()
    page.get_by_label("Amount").fill("150000")
    page.get_by_role("button", name="Save").click()
    expect(rent).to_contain_text("R$ 1.500,00")
    expect_total(page, "Balance", "R$ 3.500,00")

    page.on("dialog", lambda dialog: dialog.accept())
    rent.get_by_role("button", name="Delete").click()
    expect(rent).to_have_count(0)
    expect_total(page, "Balance", "R$ 5.000,00")


# 1994-07-17: Brazil wins its fourth World Cup.
@pytest.mark.parametrize(
    ("language", "date"), [("pt-BR", "17/07/1994"), ("en-US", "07/17/1994")]
)
def test_dates_follow_the_browser(
    new_context: CreateContextCallback, language: str, date: str
) -> None:
    context = new_context(locale=language, timezone_id="America/Sao_Paulo")
    page = context.new_page()
    page.clock.set_fixed_time(datetime.datetime(1994, 7, 17, 12))
    page.goto("/")
    add_transaction(page, "expense", "1500", f"Lunch {language}")
    lunch = page.get_by_role("row", name=f"Lunch {language}")
    expect(lunch).to_contain_text(date)
