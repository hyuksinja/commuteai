"""
Tiny holiday lookup. In production this would likely call a holiday API or
read from a maintained table; for the MVP a static calendar is sufficient
and keeps the feature builder dependency-free and fast.
"""
from datetime import date

KARNATAKA_HOLIDAYS_2026 = {
    date(2026, 1, 26), date(2026, 3, 4), date(2026, 4, 14),
    date(2026, 5, 1), date(2026, 8, 15), date(2026, 9, 5),
    date(2026, 10, 2), date(2026, 11, 8), date(2026, 12, 25),
}


def is_holiday(d: date) -> bool:
    return d in KARNATAKA_HOLIDAYS_2026
