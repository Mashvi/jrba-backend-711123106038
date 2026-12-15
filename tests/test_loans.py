
# AI-assisted (ChatGPT), checked by me.

from loans import (
    due_date,
    days_late,
    calculate_fine,
    can_borrow,
    is_overdue,
    member_summary
)


def test_due_date_is_14_days_later():
    assert due_date("2026-12-06") == "2026-12-20"


def test_days_late():
    assert days_late("2026-12-10", "2026-12-15") == 5


def test_fine_is_capped_at_100():
    assert calculate_fine("2026-10-01", "2026-11-25") == 100


def test_member_cannot_borrow_when_holding_three_books():
    assert can_borrow(2) is True
    assert can_borrow(3) is False


def test_book_is_overdue():
    assert is_overdue("2026-11-24", None, "2026-12-06") is True


def test_book_is_not_overdue_on_due_date():
    assert is_overdue("2026-12-06", None, "2026-12-06") is False


def test_member_summary_total_fine():
    loans = [
        {
            "due_on": "2026-12-01",
            "returned_on": None,
            "fine": 10
        },
        {
            "due_on": "2026-12-10",
            "returned_on": None,
            "fine": 0
        }
    ]

    result = member_summary(loans, "2026-12-06")

    assert result["active_loans"] == 2
    assert result["overdue_loans"] == 1
    assert result["total_fine"] == 10
