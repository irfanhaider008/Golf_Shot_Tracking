"""Validate and sanitize URL query parameters."""

from app.security.sanitize import sanitize_search_text


def parse_overview_params(args, project_config):
    """Return safe club, search, sort, page, and per_page from request args."""
    clubs = project_config["clubs"]
    sort_keys = {opt["value"] for opt in project_config["sort_options"]}
    per_page_options = project_config["pagination"]["per_page_options"]
    default_per_page = project_config["pagination"]["per_page"]

    club_raw = (args.get("club") or "").strip()
    club = club_raw if club_raw in clubs else None

    search = sanitize_search_text(args.get("search"))

    sort_raw = (args.get("sort") or "shot_datetime_desc").strip()
    sort = sort_raw if sort_raw in sort_keys else "shot_datetime_desc"

    try:
        page = max(1, int(args.get("page", 1)))
    except (TypeError, ValueError):
        page = 1

    try:
        per_page = int(args.get("per_page", default_per_page))
    except (TypeError, ValueError):
        per_page = default_per_page
    if per_page not in per_page_options:
        per_page = default_per_page

    return {
        "club": club,
        "search": search,
        "sort": sort,
        "page": page,
        "per_page": per_page,
    }
