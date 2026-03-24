import frappe

def execute(filters=None):
    if not filters:
        filters = {}

    conditions = ""
    values = {}

    # Filters
    if filters.get("project"):
        conditions += " AND project = %(project)s"
        values["project"] = filters.get("project")

    if filters.get("employee"):
        conditions += " AND employee = %(employee)s"
        values["employee"] = filters.get("employee")

    if filters.get("from_date"):
        conditions += " AND date >= %(from_date)s"
        values["from_date"] = filters.get("from_date")

    if filters.get("to_date"):
        conditions += " AND date <= %(to_date)s"
        values["to_date"] = filters.get("to_date")

    data = frappe.db.sql(f"""
        SELECT 
            project,
            employee,
            date,
            SUM(hours) as daily_hours
        FROM `tabTime Log`
        WHERE 1=1 {conditions}
        GROUP BY project, employee, date
        ORDER BY date DESC
    """, values, as_dict=True)

    # Columns
    columns = [
        {"label": "Project", "fieldname": "project", "fieldtype": "Link", "options": "Project", "width": 150},
        {"label": "Employee", "fieldname": "employee", "fieldtype": "Link", "options": "Employee", "width": 150},
        {"label": "Date", "fieldname": "date", "fieldtype": "Date", "width": 120},
        {"label": "Daily Hours", "fieldname": "daily_hours", "fieldtype": "Float", "width": 120},
        {"label": "Project Total", "fieldname": "project_total", "fieldtype": "Float", "width": 150},
        {"label": "Max Hours", "fieldname": "max_hours", "fieldtype": "Float", "width": 120},
        {"label": "Progress %", "fieldname": "progress", "fieldtype": "Percent", "width": 120},
        {"label": "Status", "fieldname": "status", "fieldtype": "Data", "width": 120},
    ]

    project_totals = {}
    project_max = {}

    for row in data:
        project = row.project

        # Total hours per project
        if project not in project_totals:
            total = frappe.db.sql("""
                SELECT SUM(hours)
                FROM `tabTime Log`
                WHERE project = %s
            """, project)[0][0] or 0

            project_totals[project] = total

        row["project_total"] = project_totals[project]

        if project not in project_max:
            max_hours = frappe.db.get_value("Project", project, "custom_max_hours") or 0
            project_max[project] = max_hours

        row["max_hours"] = project_max[project]

        if row["max_hours"]:
            row["progress"] = (row["project_total"] / row["max_hours"]) * 100
        else:
            row["progress"] = 0

        if row["project_total"] == 0:
            row["status"] = "Not Started"
        elif row["project_total"] < row["max_hours"]:
            row["status"] = "In Progress"
        else:
            row["status"] = "Completed"

    return columns, data