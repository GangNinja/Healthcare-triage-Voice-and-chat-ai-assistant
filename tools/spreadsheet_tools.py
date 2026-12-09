import pandas as pd
import openpyxl
from datetime import datetime
from database.db import SessionLocal
from database.models import Lead
from tools.crm_tools import get_or_create_lead, update_lead


def import_leads_from_spreadsheet(file_path: str) -> dict:
    """
    Import leads from an Excel spreadsheet into the CRM database.
    Supports .xlsx and .csv files.
    """
    try:
        if file_path.endswith(".csv"):
            df = pd.read_csv(file_path)
        else:
            df = pd.read_excel(file_path)

        df.columns = [c.lower().strip().replace(" ", "_") for c in df.columns]

        imported = 0
        skipped  = 0
        errors   = []

        COLUMN_MAP = {
            "phone":          ["phone", "mobile", "contact", "phone_number", "mobile_number"],
            "full_name":      ["full_name", "name", "lead_name", "contact_name"],
            "email":          ["email", "email_address"],
            "company":        ["company", "company_name", "organization"],
            "designation":    ["designation", "title", "job_title", "role"],
            "location":       ["location", "city", "address"],
            "industry":       ["industry", "sector"],
            "budget":         ["budget", "estimated_budget"],
            "notes":          ["notes", "remarks", "comments"],
        }

        def find_col(df_cols, aliases):
            for alias in aliases:
                if alias in df_cols:
                    return alias
            return None

        for _, row in df.iterrows():
            try:
                phone_col = find_col(df.columns, COLUMN_MAP["phone"])
                if not phone_col or pd.isna(row.get(phone_col)):
                    skipped += 1
                    continue

                phone = str(row[phone_col]).strip()
                if not phone.startswith("+"):
                    phone = "+" + phone.replace(" ", "").replace("-", "")

                data = {"source": "spreadsheet"}
                for field, aliases in COLUMN_MAP.items():
                    col = find_col(df.columns, aliases)
                    if col and not pd.isna(row.get(col)):
                        data[field] = str(row[col]).strip()

                get_or_create_lead(
                    phone=phone,
                    name=data.get("full_name"),
                    source="spreadsheet",
                )
                update_lead(phone, data)
                imported += 1

            except Exception as e:
                errors.append(str(e))
                skipped += 1

        return {
            "success":  True,
            "imported": imported,
            "skipped":  skipped,
            "errors":   errors[:5],  # Show first 5 errors only
        }

    except Exception as e:
        return {"success": False, "error": str(e)}


def create_leads_template() -> str:
    """
    Create a properly formatted Excel template for leads.
    Returns the file path.
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    if ws is None:
        ws = wb.create_sheet("Leads", 0)
    else:
        ws.title = "Leads"

    # ── Headers ─────────────────────────────────────────
    headers = [
        "Phone",          "Full Name",      "Email",
        "Company",        "Designation",    "Location",
        "Industry",       "Company Size",   "Budget",
        "WhatsApp Number","Source",         "Notes",
    ]

    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

    header_fill = PatternFill("solid", fgColor="4A5568")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    border = Border(
        left=Side(style="thin", color="CCCCCC"),
        right=Side(style="thin", color="CCCCCC"),
        top=Side(style="thin", color="CCCCCC"),
        bottom=Side(style="thin", color="CCCCCC"),
    )

    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.font      = header_fill_font = header_font
        cell.fill      = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border    = border

    # ── Sample rows ──────────────────────────────────────
    sample_rows = [
        ["+919876543210", "Rahul Sharma", "rahul@company.com", "TechCorp Pvt Ltd",
         "CEO", "Mumbai", "IT", "50-200", "₹50,000/month", "+919876543210", "LinkedIn", "Interested in automation"],
        ["+917654321098", "Priya Patel", "priya@startup.io", "StartupXYZ",
         "Founder", "Bangalore", "SaaS", "1-10", "₹20,000/month", "+917654321098", "Referral", "Follow up next week"],
    ]

    alt_fill = PatternFill("solid", fgColor="F7FAFC")

    for row_idx, row_data in enumerate(sample_rows, 2):
        fill = PatternFill("solid", fgColor="FFFFFF") if row_idx % 2 == 0 else alt_fill
        for col_idx, value in enumerate(row_data, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.fill   = fill
            cell.border = border
            cell.alignment = Alignment(vertical="center")

    # ── Column widths ────────────────────────────────────
    widths = [18, 20, 28, 22, 20, 16, 16, 14, 18, 18, 14, 30]
    for col_idx, width in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    ws.row_dimensions[1].height = 30

    # ── Instructions sheet ───────────────────────────────
    ws2 = wb.create_sheet("Instructions")
    instructions = [
        ("Column", "Description", "Example", "Required"),
        ("Phone", "Lead's phone number with country code", "+919876543210", "YES"),
        ("Full Name", "Lead's full name", "Rahul Sharma", "Recommended"),
        ("Email", "Lead's email address", "rahul@company.com", "For meetings"),
        ("Company", "Company name", "TechCorp Pvt Ltd", "Optional"),
        ("Designation", "Job title/role", "CEO", "Optional"),
        ("Location", "City or region", "Mumbai", "Optional"),
        ("Industry", "Industry/sector", "IT, Healthcare, etc.", "Optional"),
        ("Company Size", "Number of employees", "50-200, 1-10", "Optional"),
        ("Budget", "Estimated budget", "₹50,000/month", "Optional"),
        ("WhatsApp Number", "WhatsApp number (if different)", "+919876543210", "Optional"),
        ("Source", "How you got this lead", "LinkedIn, Referral", "Optional"),
        ("Notes", "Any additional notes", "Interested in automation", "Optional"),
    ]

    h_font = Font(bold=True, color="FFFFFF")
    h_fill = PatternFill("solid", fgColor="764ba2")

    for row_idx, row in enumerate(instructions, 1):
        for col_idx, val in enumerate(row, 1):
            cell = ws2.cell(row=row_idx, column=col_idx, value=val)
            if row_idx == 1:
                cell.font = h_font
                cell.fill = h_fill
            cell.border = border
            cell.alignment = Alignment(wrap_text=True, vertical="center")

    for col_idx, width in enumerate([20, 35, 25, 12], 1):
        ws2.column_dimensions[get_column_letter(col_idx)].width = width

    path = "./data/leads_template.xlsx"
    wb.save(path)
    return path
