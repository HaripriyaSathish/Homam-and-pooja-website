"""“Export to Excel (CSV)” for admin lists: tick rows (or “Select all”), choose the action, press Go.
The file is UTF-8 with a BOM so Excel shows ₹ and Tamil / Hindi names correctly."""
import csv

from django.http import HttpResponse
from django.utils import timezone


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
