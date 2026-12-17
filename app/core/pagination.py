"""The one paginator for staff lists: page size 20 by default, at most 100 (BR4.5)."""

from dataclasses import dataclass

from core.errors import Invalid

DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100


@dataclass(frozen=True)
class PageRequest:
    page: int
    page_size: int


def _positive_int(params, name: str, default: int, maximum: int | None = None) -> int:
    raw = params.get(name)
    if raw in (None, ""):
        return default
    try:
        value = int(raw)
    except (TypeError, ValueError):
        raise Invalid(name, "Enter a whole number.") from None
    if value < 1:
        raise Invalid(name, "Enter a number of 1 or more.")
    if maximum is not None and value > maximum:
        raise Invalid(name, f"Enter a number of {maximum} or less.")
    return value


def page_request(params) -> PageRequest:
    return PageRequest(
        page=_positive_int(params, "page", 1),
        page_size=_positive_int(params, "page_size", DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE),
    )


def paginate(queryset, params) -> dict:
    """Return {count, page, page_size, results}; a page past the end is simply empty."""
    request = page_request(params)
    start = (request.page - 1) * request.page_size
    return {
        "count": queryset.count(),
        "page": request.page,
        "page_size": request.page_size,
        "results": list(queryset[start : start + request.page_size]),
    }
