app_name = "fec_custom"
app_title = "FEC Custom"
app_publisher = "FEC"
app_description = "FEC site customisations (fec.metadaftr.com): custom fields, property setters, workflows, print formats, client scripts, permissions."
app_email = "admin@metadaftr.com"
app_license = "mit"

# ---------------------------------------------------------------------------
# Install / migrate
# ---------------------------------------------------------------------------
# Custom Fields are created from code (data/custom_fields.json) instead of a
# fixture: one field whose `options` doctype is missing would make Frappe skip
# the whole custom_field.json fixture. make_custom_fields() is idempotent and
# version aware.
after_install = "fec_custom.setup.after_install"
after_migrate = "fec_custom.setup.after_migrate"

# ---------------------------------------------------------------------------
# Overrides (behaviour changes that live made directly in core Python files)
# ---------------------------------------------------------------------------
override_doctype_class = {
    "Sales Order": "fec_custom.overrides.sales_order.SalesOrder",
}

# ---------------------------------------------------------------------------
# Fixtures (site level customisations exported from the live site)
# ---------------------------------------------------------------------------
fixtures = [
    {"dt": "Workflow State", "filters": []},
    {"dt": "Workflow Action Master", "filters": []},
    {
        "dt": "Workflow",
        "filters": [["name", "in", ["Sales Invoice Workflow", "Proforma Workflow"]]],
    },
    {
        "dt": "Print Format",
        "filters": [
            [
                "name",
                "in",
                [
                    "Sale Invoice Print format",
                    "FEC Proforma Invoice",
                    "FEC Proforma Invoice2",
                    "FEC Print Format",
                ],
            ]
        ],
    },
    {"dt": "Property Setter", "filters": []},
    {"dt": "Client Script", "filters": []},
    {"dt": "Email Template", "filters": [["name", "in", ["Dispatch Notification"]]]},
    {"dt": "Translation", "filters": []},
    {"dt": "Custom DocPerm", "filters": []},
    # Document Naming Rule is synced from code (naming_rules.py) instead of a
    # fixture: fixture sync would reset the live `counter` on every migrate.
]
