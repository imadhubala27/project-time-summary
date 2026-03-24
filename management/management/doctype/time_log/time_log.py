# Copyright (c) 2026, Madhu and contributors

import frappe
from frappe.model.document import Document


class TimeLog(Document):

    def validate(self):
        self.validate_employee_daily_hours()
        self.validate_project_max_hours()

    def validate_employee_daily_hours(self):
        total = frappe.db.sql("""
            SELECT SUM(hours)
            FROM `tabTime Log`
            WHERE employee = %s
            AND date = %s
            AND name != %s
            AND docstatus != 2
        """, (self.employee, self.date, self.name))[0][0] or 0

        total += self.hours or 0

        if total > 8:
            frappe.throw(
                f" Cannot log more than 8 hours/day."
            )

    def validate_project_max_hours(self):
        project_max = frappe.db.get_value("Project", self.project, "custom_max_hours") or 0

        total = frappe.db.sql("""
            SELECT SUM(hours)
            FROM `tabTime Log`
            WHERE project = %s
            AND name != %s
            AND docstatus != 2
        """, (self.project, self.name))[0][0] or 0

        total += self.hours or 0

        if project_max and total > project_max:
            frappe.throw(
                f" Project max hours exceeded.\nAllowed: {project_max}, Current: {total}"
            )