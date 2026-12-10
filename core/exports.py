"""“Export to Excel” for admin lists: tick rows (or “Select all”), choose the action, press Go.

Gives a formatted .xlsx in the site colours: maroon title banner, gold header row, banded rows, ₹ amounts,
coloured status cells (Paid = green, Pending = amber, Failed = red …), a totals row, frozen header and filters.
csv_response() is kept for anyone who needs a plain CSV."""
import csv
import io
from decimal import Decimal

from django.http import HttpResponse
from django.utils import timezone

MAROON, DARK, GOLD, BAND, INK = "9B0E07", "7A0A05", "E9B04F", "FFF8EE", "3B1F1A"
# words in a cell → (fill, font colour)
STATUS_COLOURS = [
    (("paid", "confirmed", "completed", "shown", "closed", "yes"), ("E3F4E1", "1E6B2A")),
    (("pending", "awaiting", "new", "scheduled", "on-call", "contacted"), ("FFF1D6", "8A5A00")),
    (("failed", "cancelled", "hidden", "refunded", "no"), ("FBE0DE", "9B0E07")),
]
STATUS_HEADERS = ("payment", "status", "on website", "visible", "online", "in person")


def _status_style(value):
    v = str(value).strip().lower()
    for words, style in STATUS_COLOURS:
        for w in words:
            if v == w or (w not in ("yes", "no") and v.startswith(w)):
                return style
    return None


def excel_response(filename, header, rows, title=None, totals=True):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    from core.models import SiteSettings

    rows = [["" if v is None else v for v in r] for r in rows]
    now = timezone.localtime()
    site = SiteSettings.objects.first()
    fill = lambda c: PatternFill("solid", start_color=c, end_color=c)
    thin = Side(style="thin", color="E6CFA8")
    box = Border(left=thin, right=thin, top=thin, bottom=thin)
    n = len(header)
    last = get_column_letter(n)
    money = [i for i, h in enumerate(header) if "₹" in h]
    status = [i for i, h in enumerate(header) if any(k in h.lower() for k in STATUS_HEADERS)]

    wb = Workbook()
    ws = wb.active
    ws.title = (title or filename.replace("-", " ").title())[:31]

    # banner
    brand = (site.site_name if site else "") or "Shastrigal"
    banner = [(f"SHASTRIGAL  ·  {brand}", Font(name="Georgia", size=18, bold=True, color=GOLD), 32),
              (f"{title or filename.replace('-', ' ').title()}  —  {len(rows)} record(s), exported {now:%d %b %Y, %I:%M %p}",
               Font(name="Georgia", size=11, italic=True, color="FFFFFF"), 20)]
    if site:
        banner.append((f"{site.phone_primary}   |   {site.email}", Font(size=9, color="FBE3B5"), 16))
    for r, (text, font, height) in enumerate(banner, 1):
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=n)
        c = ws.cell(r, 1, text)
        c.font, c.alignment = font, Alignment(horizontal="left", vertical="center", indent=1)
        ws.row_dimensions[r].height = height
        for k in range(1, n + 1):
            ws.cell(r, k).fill = fill(MAROON)
    gold_row = len(banner) + 1
    for k in range(1, n + 1):
        ws.cell(gold_row, k).fill = fill(GOLD)
    ws.row_dimensions[gold_row].height = 4

    # header
    hr = gold_row + 2
    for k, h in enumerate(header, 1):
        c = ws.cell(hr, k, h)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = fill(DARK)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = box
    ws.row_dimensions[hr].height = 30

    # data
    widths = [min(max(len(str(h)) + 2, 10), 40) for h in header]
    for i, row in enumerate(rows):
        r = hr + 1 + i
        for k, v in enumerate(row):
            if k in money and v != "":
                try:
                    v = float(v)
                except (TypeError, ValueError):
                    pass
            c = ws.cell(r, k + 1, v)
            c.border = box
            c.fill = fill(BAND if i % 2 == 0 else "FFFFFF")
            c.font = Font(color=INK, size=10, bold=(k == 0))
            c.alignment = Alignment(vertical="top", wrap_text=len(str(v)) > 40)
            if k in money and isinstance(v, (int, float, Decimal)):
                c.number_format = '"₹"#,##0.00'
                c.alignment = Alignment(horizontal="right", vertical="top")
                c.font = Font(color=MAROON, size=10, bold=True)
            if k in status and v != "":
                style = _status_style(v)
                if style:
                    c.fill, c.font = fill(style[0]), Font(bold=True, size=10, color=style[1])
                    c.alignment = Alignment(horizontal="center", vertical="top")
            if isinstance(v, str) and v.startswith("http"):
                c.hyperlink, c.font = v, Font(size=9, color="1F5FA8", underline="single")
            widths[k] = max(widths[k], min(len(str(v)) + 2, 48))
    end = hr + len(rows)

    # totals row for ₹ columns
    if totals and money and rows:
        tr = end + 1
        for k in range(1, n + 1):
            c = ws.cell(tr, k)
            c.fill, c.border = fill(GOLD), box
            c.font = Font(bold=True, color=MAROON)
        ws.cell(tr, 1, "TOTAL")
        for k in money:
            col = get_column_letter(k + 1)
            c = ws.cell(tr, k + 1, f"=SUBTOTAL(9,{col}{hr + 1}:{col}{end})")
            c.number_format = '"₹"#,##0.00'
            c.alignment = Alignment(horizontal="right")

    for k, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(k)].width = w
    ws.freeze_panes = f"B{hr + 1}"
    if rows:
        ws.auto_filter.ref = f"A{hr}:{last}{end}"
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = MAROON
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = f"{hr}:{hr}"
    ws.oddFooter.center.text = "Shastrigal  ·  Page &P of &N"

    buf = io.BytesIO()
    wb.save(buf)
    response = HttpResponse(buf.getvalue(),
                            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"] = f'attachment; filename="{filename}-{now:%Y-%m-%d}.xlsx"'
    return response


def csv_response(filename, header, rows):
    stamp = timezone.localtime().strftime("%Y-%m-%d")
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="{filename}-{stamp}.csv"'
    response.write("﻿")
    writer = csv.writer(response)
    writer.writerow(header)
    for row in rows:
        writer.writerow(["" if v is None else v for v in row])
    return response


def local(dt, fmt="%d-%m-%Y %H:%M"):
    return timezone.localtime(dt).strftime(fmt) if dt else ""
