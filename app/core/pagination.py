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


def page_errors(params) -> dict[str, list[str]]:
    """The messages for a bad page and page_size, so one 422 can name them with other fields."""
    errors = {}
    for name in ("page", "page_size"):
        try:
            page_request({name: params.get(name)})
        except Invalid as exc:
            errors.update(exc.fields)
    return errors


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


def paginate_or_first(queryset, params) -> dict:
    """Like paginate, but a page past the end shows page 1 instead of an empty page.

    Only an out-of-range page number falls back; an invalid page or page_size still
    raises Invalid (422), so a bad request is never hidden.
    """
    page = paginate(queryset, params)
    if page["results"] or page["page"] == 1:
        return page
    return paginate(queryset, {"page": 1, "page_size": page["page_size"]})


def page_links(page: dict, params) -> dict:
    """Previous and next links that keep every other field of the query (BR3.7)."""

    def link(number):
        query = params.copy()
        query["page"] = number
        return f"?{query.urlencode()}"

    shown_so_far = page["page"] * page["page_size"]
    return {
        "previous_url": link(page["page"] - 1) if page["page"] > 1 else None,
        "next_url": link(page["page"] + 1) if shown_so_far < page["count"] else None,
    }
