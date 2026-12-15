
# AI-assisted (ChatGPT), checked by me.

from loans import due_date


def test_due_date_is_14_days_later():
    assert due_date("2026-12-06") == "2026-12-20"


from loans import days_late


def test_days_late():
    assert days_late("2026-12-10", "2026-12-15") == 5