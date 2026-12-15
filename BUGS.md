# Task 4 – Bug Fix Report

# AI-assisted (ChatGPT), checked by me.

| # | Function | What goes wrong | Cause in code | Fix | How I found it |
|---|---|---|---|---|---|
| 1 | due_date | Due date is one day early. | Uses `LOAN_DAYS - 1`. | Changed to `LOAN_DAYS`. | Wrote a test expecting 14 days after borrowing. |
| 2 | days_late | Late days are calculated incorrectly. | Date subtraction is reversed. | Changed to returned date minus due date. | Tested a return five days after the due date. |
| 3 | calculate_fine | Fine cap is not applied correctly. | Compares late days with `MAX_FINE`. | Changed the check to compare the fine amount with `MAX_FINE`. | Tested a loan 55 days late. |
| 4 | can_borrow | A member can borrow more than three books. | Uses `<= MAX_ACTIVE_LOANS`. | Changed to `< MAX_ACTIVE_LOANS`. | Tested borrowing with two and three active loans. |
| 5 | is_overdue | Date comparison causes an error. | Compares a date object with a string. | Converts both dates using `date.fromisoformat()`. | Tested overdue and due-date cases. |
| 6 | member_summary | Total fine calculation fails. | Uses `loan["fines"]` instead of `loan["fine"]`. | Corrected the dictionary key to `fine`. | Tested the member summary with sample loan records. |