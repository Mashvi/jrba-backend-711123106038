
# AI-assisted (ChatGPT), checked by me.

from loans import due_date


def test_due_date_is_14_days_later():
    assert due_date("2026-12-06") == "2026-12-20"
