"""Roles that the FEC customisations depend on.

The live site has one site-created role, `Proforma Invoice Creator`, used by
both workflows and by the custom DocPerms. Standard ERPNext roles are skipped.
"""

from __future__ import annotations

import frappe

CUSTOM_ROLES = [
    {"role_name": "Proforma Invoice Creator", "desk_access": 1},
]


def ensure_roles() -> None:
    for row in CUSTOM_ROLES:
        name = row["role_name"]
        if frappe.db.exists("Role", name):
            continue
        frappe.get_doc({"doctype": "Role", **row}).insert(ignore_permissions=True)
        print(f"fec_custom: created role {name}")
