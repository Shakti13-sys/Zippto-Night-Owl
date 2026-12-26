"""Validated global filters. Every value reaches SQL as a bound parameter."""
from dataclasses import dataclass
from datetime import date
from typing import Literal

from fastapi import HTTPException, Query

from . import config


@dataclass(frozen=True)
class Filters:
    city: str | None = None
    week: int | None = None
    hour_band: str | None = None
    group: str | None = None
    date_from: date = config.LAUNCH
    date_to: date = config.DATA_END


def make(city="all", week="all", hour_band="all", group="all", date_from=None, date_to=None):
    def bad(message):
        raise HTTPException(422, message)
    if city != "all" and city not in config.CITIES:
        bad(f"Unknown city. Use one of: all, {', '.join(config.CITIES)}")
    if week != "all" and week not in {f"W{i}" for i in range(1, 17)}:
        bad("week must be 'all' or W1 to W16")
    start, end = date_from or config.LAUNCH, date_to or config.DATA_END
    if start > end:
        bad("date_from must not be after date_to")
    return Filters(None if city == "all" else city, None if week == "all" else int(week[1:]),
                   None if hour_band == "all" else hour_band, None if group == "all" else group, start, end)


def query_filters(
    city: str = "all", week: str = "all", hour_band: Literal["all", "night", "day"] = "all",
    group: Literal["all", "free_delivery", "control"] = "all",
    date_from: date | None = Query(None), date_to: date | None = Query(None),
):
    return make(city, week, hour_band, group, date_from, date_to)
