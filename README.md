# fec_custom

Customisations for the **FEC** site (`https://fec.metadaftr.com`), packaged as a
standalone Frappe app so they can be installed on a fresh bench instead of being
clicked together by hand.

The live site was read **read-only** (HTTP GET only) on 2026-12-14 and had no
custom app installed - every customisation below existed only as database
records. This app is the single source of truth for them.

## What is inside

| Customisation | Where | Applied by |
|---|---|---|
| 37 Custom Fields (Address, Branch, Customer, Employee, Sales/POS Invoice, Tax Category, ...) | `fec_custom/data/custom_fields.json` + `custom_fields.py` | `after_install` / `after_migrate` |
| 121 Property Setters | `fixtures/05_property_setters.json` | fixture sync |
| 4 FEC Print Formats (Sales Invoice x2, Sales Order x2) | `fixtures/04_print_formats.json` | fixture sync |
| 2 Workflows (Sales Invoice, Proforma) + states + actions | `fixtures/01..03_workflow*.json` | fixture sync |
| 1 Client Script (`Custom Zatca Status`) | `fixtures/06_client_scripts.json` | fixture sync |
| 1 Email Template (`Dispatch Notification`) | `fixtures/07_email_templates.json` | fixture sync |
| 1 Translation (Sales Order -> Proforma Invoice) | `fixtures/08_translations.json` | fixture sync |
| 4 Document Naming Rules | `fixtures/09_document_naming_rules.json` | fixture sync |
| 299 Custom DocPerms | `fixtures/10_custom_docperms.json` | fixture sync |

Not included on purpose:

* the 83 `is_system_generated` custom fields - they belong to `ksa_compliance`
  and are created when that app is installed,
* standard notifications / reports / dashboards / charts / number cards /
  workspaces - no site level copies exist on live.

## Why custom fields are code and not a fixture

A `custom_field.json` fixture is all-or-nothing: one field whose `options`
doctype is missing makes Frappe skip the whole file. `make_custom_fields()` is
idempotent, skips doctypes that are not installed, skips fields whose `options`
doctype is absent, never shadows a standard `DocField`, and re-applies the
`FEC Custom` module tag on every migrate.

## Install

```bash
bench get-app /path/to/fec_custom
bench --site <site> install-app fec_custom
bench --site <site> migrate
```

`after_install` runs before `sync_fixtures`, so the custom fields exist before
the property setters / print formats that reference them are imported.
