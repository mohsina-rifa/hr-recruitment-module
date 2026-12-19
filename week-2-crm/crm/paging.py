"""Shared paging (contract section 5; BR2.14; NFR7.1).

A page holds 50 items and starts at 1. A bad page value is a 422 naming `page`; a page
past the last returns an empty results list.
"""

from crm.api_errors import ValidationFailed

PAGE_SIZE = 50
BAD_PAGE_MESSAGE = "Must be a whole number of 1 or more."


def parse_page(raw) -> int:
    if raw is None:
        return 1
    try:
        page = int(raw)
    except (TypeError, ValueError) as exc:
        raise ValidationFailed(fields={"page": BAD_PAGE_MESSAGE}) from exc
    if page < 1:
        raise ValidationFailed(fields={"page": BAD_PAGE_MESSAGE})
    return page


def paginate(queryset, raw_page) -> dict:
    """Return the Page body. The queryset must already have a stable order."""
    page = parse_page(raw_page)
    start = (page - 1) * PAGE_SIZE
    return {
        "count": queryset.count(),
        "page": page,
        "page_size": PAGE_SIZE,
        "results": list(queryset[start : start + PAGE_SIZE]),
    }
