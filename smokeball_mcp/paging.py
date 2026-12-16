"""Paging rules shared by discovery, the workflow guide and list results."""

import json

from .client import DEFAULT_LIMIT, MAX_LIMIT, PAGE_KEYS, VendorHTTPError

# Filter or parent ID accepted in addition to limit and offset.
PAGED = {
    "search_staff": "query",
    "list_contacts": None,
    "list_matters": None,
    "list_leads": None,
    "list_matter_types": None,
    "list_tasks": "matter_id",
    "list_events": "matter_id",
    "list_memos_on_matter": "matter_id",
    "list_fees": "matter_id",
    "list_expenses": "matter_id",
    "list_invoices": "matter_id",
    "list_activity_codes": None,
    "list_bank_accounts": None,
    "list_transactions": "account_id",
    "list_files_on_matter": "matter_id",
    "get_file_history": "matter_id",
    "get_folder_history": "matter_id",
    "list_referral_types": None,
}

SINGLE_RESPONSE = {
    "list_matter_type_categories": None,
    "list_stage_sets": None,
    "list_matter_stage_mappings": None,
    "list_authorization_groups": None,
    "list_plugins": None,
    "list_plugin_subscriptions": None,
    "list_layout_designs": None,
    "list_layouts_on_matter": "matter_id",
    "list_matter_items": "matter_id",
    "list_webhook_subscriptions": None,
    "list_webhook_event_types": None,
}

_PARAMETERS = {
    "limit": {"default": DEFAULT_LIMIT, "maximum": MAX_LIMIT},
    "offset": {"default": 0},
}
PAGINATION = {
    name: {"class": "PG-A" if scope else "PG-B", "parameters": _PARAMETERS}
    for name, scope in PAGED.items()
}
PAGINATION.update(
    {name: {"class": "PG-D", "parameters": {}} for name in SINGLE_RESPONSE}
)


def page_json(data, limit: int | None = None, offset: int = 0) -> str:
    """Keep vendor envelopes and counts. A full page alone cannot prove another exists."""
    if isinstance(data, list):
        data = {"value": data}
    if not isinstance(data, dict):
        raise VendorHTTPError(502, "The request failed.")
    rows = next(
        (data[key] for key in PAGE_KEYS if isinstance(data.get(key), list)),
        None,
    )
    if rows is None:
        # Some configuration endpoints return a keyed object rather than a list.
        if limit is not None:
            raise VendorHTTPError(502, "The request failed.")
        returned = len(data)
    else:
        returned = len(rows)

    more = None
    next_offset = None
    if limit is not None:
        total = data.get("totalCount", data.get("total"))
        if type(total) is int and total >= 0:
            more = offset + returned < total
        elif returned < limit:
            more = False
        if returned and more is not False:
            next_offset = offset + returned
    vendor_meta = data.get("meta")
    meta = dict(vendor_meta) if isinstance(vendor_meta, dict) else {}
    meta.update(
        returned=returned, requested_limit=limit, has_more=more, next_offset=next_offset
    )
    return json.dumps({**data, "meta": meta}, indent=2)
