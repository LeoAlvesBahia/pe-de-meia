from playwright.sync_api import Page, expect


def test_opens_with_no_transactions(page: Page) -> None:
    page.goto("/")
    expect(page.get_by_text("No transactions this month.")).to_be_visible()
