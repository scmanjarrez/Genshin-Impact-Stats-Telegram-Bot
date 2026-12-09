"""Pure pagination helpers for paged Telegram listings."""

from collections.abc import Sequence
from math import ceil


def page_count(total: int, page_size: int) -> int:
    """Return the number of pages needed to show all items.

    An empty listing still has one page so that callers always have a
    valid page to render.

    Args:
        total: Total number of items in the listing.
        page_size: Maximum number of items shown per page.

    Returns:
        The number of pages, always at least one.
    """
    if total <= 0:
        return 1
    return max(1, ceil(total / page_size))


def clamp_page(page: int, total: int, page_size: int) -> int:
    """Return the page index bounded to the valid range.

    Pages are zero-based. Requests below zero map to the first page and
    requests beyond the last page map to the last page.

    Args:
        page: Requested zero-based page index.
        total: Total number of items in the listing.
        page_size: Maximum number of items shown per page.

    Returns:
        A page index within the interval from zero to the last page.
    """
    last = page_count(total, page_size) - 1
    return min(max(page, 0), last)


def page_slice[T](
    items: Sequence[T], page: int, page_size: int
) -> Sequence[T]:
    """Return the items that belong to the requested page.

    The requested page is clamped to the valid range before slicing, so
    out-of-range requests return the nearest existing page.

    Args:
        items: Full sequence of items in the listing.
        page: Requested zero-based page index.
        page_size: Maximum number of items shown per page.

    Returns:
        The slice of items that forms the requested page.
    """
    current = clamp_page(page, len(items), page_size)
    start = current * page_size
    return items[start : start + page_size]
