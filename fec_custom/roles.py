"""Roles that the FEC customisations depend on.

The live site has two site-created roles, both created on 2025-02-06 and used
by the workflows, custom DocPerms and Custom Fields:

* `Proforma Invoice Creator`
* `Financial Manager`

Standard ERPNext roles are skipped. `ensure_roles` runs on after_install and
after_migrate and only creates a role when it does not exist yet.
"""

from __future__ import annotations

import frappe

CUSTOM_ROLES = [
    {"role_name": "Proforma Invoice Creator", "desk_access": 1},
    {"role_name": "Financial Manager", "desk_access": 1},
]


def ensure_roles() -> None:
    for row in CUSTOM_ROLES:
        name = row["role_name"]
        if frappe.db.exists("Role", name):
            continue
        frappe.get_doc({"doctype": "Role", **row}).insert(ignore_permissions=True)
        print(f"fec_custom: created role {name}")
