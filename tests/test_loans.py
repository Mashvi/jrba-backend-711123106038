
# AI-assisted (ChatGPT), checked by me.

from loans import (
    can_borrow,
    due_date,
    days_late,
    calculate_fine
)

can_borrow,

def test_due_date_is_14_days_later():
    assert due_date("2026-12-06") == "2026-12-20"


def test_days_late():
    assert days_late("2026-12-10", "2026-12-15") == 5


def test_fine_is_capped_at_100():
    assert calculate_fine("2026-10-01", "2026-11-25") == 100

def test_member_cannot_borrow_when_holding_three_books():
    assert can_borrow(2) is True
    assert can_borrow(3) is False