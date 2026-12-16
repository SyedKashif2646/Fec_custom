"""Sales Order overrides matching the FEC live site.

Live's `erpnext/selling/doctype/sales_order/sales_order.py` has two validations
commented out:

1. `validate_po` - "Expected Delivery Date cannot be before Purchase Order Date"
2. `validate_delivery_date` - "Expected Delivery Date should be after Sales
   Order Date"

They are disabled here via `override_doctype_class` so core ERPNext files stay
untouched. Everything else in both methods is the stock behaviour.

Compatible with ERPNext v14, v15 and v16: both stock methods are identical in
all three versions except for the single-value getter, which is resolved
through `fec_custom.compat.get_single_value`.
"""

from __future__ import annotations

import frappe
from frappe import _
from frappe.utils import cint, get_link_to_form, getdate

from erpnext.selling.doctype.sales_order.sales_order import (
    SalesOrder as ERPNextSalesOrder,
)

from fec_custom import compat


class SalesOrder(ERPNextSalesOrder):
    def validate_po(self):
        # FEC: the "delivery date before PO date" check is intentionally disabled.
        if self.po_no and self.customer and not self.skip_delivery_note:
            so = frappe.db.sql(
                "select name from `tabSales Order` \
				where ifnull(po_no, '') = %s and name != %s and docstatus < 2\
				and customer = %s",
                (self.po_no, self.name, self.customer),
            )
            if so and so[0][0]:
                if cint(
                    compat.get_single_value(
                        "Selling Settings", "allow_against_multiple_purchase_orders"
                    )
                ):
                    frappe.msgprint(
                        _(
                            "Warning: Sales Order {0} already exists against Customer's Purchase Order {1}"
                        ).format(frappe.bold(so[0][0]), frappe.bold(self.po_no)),
                        alert=True,
                    )
                else:
                    frappe.throw(
                        _(
                            "Sales Order {0} already exists against Customer's Purchase Order {1}. To allow multiple Sales Orders, Enable {2} in {3}"
                        ).format(
                            frappe.bold(so[0][0]),
                            frappe.bold(self.po_no),
                            frappe.bold(
                                _("'Allow Multiple Sales Orders Against a Customer's Purchase Order'")
                            ),
                            get_link_to_form("Selling Settings", "Selling Settings"),
                        )
                    )

    def validate_delivery_date(self):
        if self.order_type == "Sales" and not self.skip_delivery_note:
            delivery_date_list = [d.delivery_date for d in self.get("items") if d.delivery_date]
            max_delivery_date = max(delivery_date_list) if delivery_date_list else None
            if (max_delivery_date and not self.delivery_date) or (
                max_delivery_date and getdate(self.delivery_date) != getdate(max_delivery_date)
            ):
                self.delivery_date = max_delivery_date
            if self.delivery_date:
                for d in self.get("items"):
                    if not d.delivery_date:
                        d.delivery_date = self.delivery_date
                # FEC: the "delivery date should be after Sales Order Date" check
                # is intentionally disabled.
            else:
                frappe.throw(_("Please enter Delivery Date"))

        self.validate_sales_mntc_quotation()
