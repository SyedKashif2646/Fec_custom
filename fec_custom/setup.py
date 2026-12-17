"""Install / migrate hooks for fec_custom."""

from __future__ import annotations

import json
import os

import frappe

from fec_custom import compat
from fec_custom.custom_fields import MODULE, make_custom_fields
from fec_custom.naming_rules import sync_document_naming_rules
from fec_custom.roles import ensure_roles

FIXTURES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures")
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

# Fixture files whose DocType has a `module` field. Everything the app ships
# must stay tagged with the FEC Custom module.
MODULE_TAGGED_FIXTURES = {
    "Print Format": "04_print_formats.json",
    "Property Setter": "05_property_setters.json",
    "Client Script": "06_client_scripts.json",
}


def after_install():
    apply_customisations()


def after_migrate():
    apply_customisations()


def apply_customisations():
    """Everything that must be true after every install / migrate.

    Fixtures are synced by Frappe itself (after_install -> sync_fixtures), this
    only handles what fixtures cannot: the custom field definitions and keeping
    the module tag on records that other apps try to re-tag on migrate.
    """
    ensure_ksa_compatibility()
    make_custom_fields()
    retag_customisations()
    ensure_roles()
    sync_document_naming_rules()
    ensure_docperm_doctypes()


def ensure_ksa_compatibility():
    """Clean customisations left over from a different ksa_compliance version.

    When a site DB came from a newer/older KSA Compliance release, some
    DocType rows (e.g. `ZATCA Return Against Reference` from 0.63.x on a
    0.41.2 bench) may exist in the database without their controller module.
    Saving a document that has a Link/Table field pointing at such a broken
    doctype raises ImportError ("No module named
    ksa_compliance...zatca_return_against_reference"). Remove those stale
    references so core documents keep saving on any supported KSA version.
    """
    if "ksa_compliance" not in frappe.get_installed_apps():
        return
    ksa_doctypes = frappe.get_all(
        "DocType", fields=["name"], filters={"module": "KSA Compliance"}, limit_page_length=0
    )
    broken = {row.name for row in ksa_doctypes if not compat.is_doctype_loadable(row.name)}
    if not broken:
        return

    broken_list = list(broken)
    for cf in frappe.get_all(
        "Custom Field",
        fields=["name", "dt", "fieldname", "options"],
        filters=[["options", "in", broken_list]],
        limit_page_length=0,
    ):
        frappe.delete_doc("Custom Field", cf.name, force=True, ignore_permissions=True)
        print(
            f"fec_custom: removed stale KSA custom field {cf.dt}.{cf.fieldname} "
            f"(doctype {cf.options} not available in installed ksa_compliance)"
        )
    for cf in frappe.get_all(
        "Custom Field",
        fields=["name", "dt", "fieldname"],
        filters=[["dt", "in", broken_list]],
        limit_page_length=0,
    ):
        frappe.delete_doc("Custom Field", cf.name, force=True, ignore_permissions=True)
        print(f"fec_custom: removed custom field {cf.name} on stale KSA doctype {cf.dt}")

    for doctype in broken:
        for row in frappe.get_all(
            "Property Setter", fields=["name"], filters={"doc_type": doctype}, limit_page_length=0
        ):
            frappe.delete_doc("Property Setter", row.name, force=True, ignore_permissions=True)
        for row in frappe.get_all(
            "Custom DocPerm", fields=["name"], filters={"parent": doctype}, limit_page_length=0
        ):
            frappe.delete_doc("Custom DocPerm", row.name, force=True, ignore_permissions=True)

    frappe.db.commit()
    frappe.clear_cache()


def retag_customisations():
    """Tag every shipped customisation record with module = FEC Custom.

    Only doctypes that actually have a `module` field are touched, and only the
    records that belong to this app (listed in its fixtures). Nothing else is
    modified (modified timestamp is left as is).
    """
    for doctype, filename in MODULE_TAGGED_FIXTURES.items():
        if not frappe.get_meta(doctype).has_field("module"):
            continue
        path = os.path.join(FIXTURES_DIR, filename)
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as handle:
            names = [row["name"] for row in json.load(handle) if row.get("name")]
        if not names:
            continue
        frappe.db.set_value(
            doctype,
            {"name": ["in", names]},
            "module",
            MODULE,
            update_modified=False,
        )

    # Custom Fields, including the workflow_state ones that Workflow creates
    fields_path = os.path.join(DATA_DIR, "custom_fields.json")
    if os.path.exists(fields_path):
        with open(fields_path, encoding="utf-8") as handle:
            for row in json.load(handle):
                name = frappe.db.get_value(
                    "Custom Field", {"dt": row["dt"], "fieldname": row["fieldname"]}, "name"
                )
                if name:
                    frappe.db.set_value("Custom Field", name, "module", MODULE, update_modified=False)

    frappe.db.commit()


def ensure_docperm_doctypes():
    """Drop custom docperms whose DocType is not installed.

    Custom DocPerm is imported with ignore_links, so a permission row can
    survive for a doctype that this site does not have (for example a doctype
    from an app that is not installed). Those rows are harmless but noisy.
    """
    rows = frappe.db.get_all("Custom DocPerm", fields=["name", "parent"])
    doctypes = {row.parent for row in rows}
    missing = [dt for dt in doctypes if not frappe.db.exists("DocType", dt)]
    for doctype in missing:
        names = [row.name for row in rows if row.parent == doctype]
        for name in names:
            frappe.delete_doc("Custom DocPerm", name, force=True, ignore_permissions=True)
        print(f"fec_custom: removed {len(names)} custom docperm rows for missing doctype {doctype}")
