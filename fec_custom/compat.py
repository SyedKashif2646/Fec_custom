"""Runtime compatibility helpers for Frappe / ERPNext v14, v15 and v16, and
KSA Compliance 0.35.x through 0.63.x.

Only feature / version detection lives here - no business logic.
"""

from __future__ import annotations

import re

import frappe


def _major(version: str | None) -> int:
    match = re.match(r"(\d+)", version or "")
    return int(match.group(1)) if match else 0


def frappe_major() -> int:
    """14, 15 or 16 (0 if unknown)."""
    return _major(getattr(frappe, "__version__", ""))


def erpnext_major() -> int:
    try:
        from erpnext import __version__ as version
    except Exception:
        return 0
    return _major(version)


def ksa_version() -> str:
    """Version string of ksa_compliance (e.g. '0.41.2', '0.63.1') or ''."""
    try:
        from ksa_compliance import __version__ as version
    except Exception:
        return ""
    return version or ""


def ksa_major_minor() -> tuple[int, int]:
    match = re.match(r"(\d+)\.(\d+)", ksa_version())
    return (int(match.group(1)), int(match.group(2))) if match else (0, 0)


def has_doctype(doctype: str | None) -> bool:
    return bool(doctype and frappe.db.exists("DocType", doctype))


def is_doctype_loadable(doctype: str | None) -> bool:
    """True when the DocType exists AND its controller module can be imported.

    A DocType row can survive in the database after another app version is
    uninstalled/downgraded (e.g. KSA Compliance 0.63 -> 0.41.2). Referencing
    such a DocType (Table/Link field, new doc template) raises ImportError at
    runtime, so feature gates must check this, not just `tabDocType` presence.
    """
    if not has_doctype(doctype):
        return False
    try:
        try:
            from frappe.model.document import get_controller  # v15 / v16
        except ImportError:
            from frappe.model.base_document import get_controller  # v14
        get_controller(doctype)
        return True
    except Exception:
        return False


def has_field(doctype: str | None, fieldname: str | None) -> bool:
    """True when the doctype is installed and exposes the field (standard or custom)."""
    if not (doctype and fieldname) or not has_doctype(doctype):
        return False
    return bool(frappe.get_meta(doctype).has_field(fieldname))


def get_single_value(doctype: str, fieldname: str):
    """`frappe.get_single_value` (v15+) with fallback to `frappe.db.get_single_value` (v14)."""
    getter = getattr(frappe, "get_single_value", None)
    if getter:
        return getter(doctype, fieldname)
    return frappe.db.get_single_value(doctype, fieldname)
