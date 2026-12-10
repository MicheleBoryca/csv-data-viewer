"""Parse CSV files and calculate small dataset summaries."""
import csv
import io
import math

MAX_BYTES = 1024 * 1024
MAX_ROWS = 10000
MAX_COLUMNS = 50
PREVIEW_ROWS = 100


def analyze_csv(data):
    if not data or len(data) > MAX_BYTES:
        raise ValueError('Choose a nonempty CSV file no larger than 1 MB.')
    try:
        reader = csv.reader(io.StringIO(data.decode('utf-8-sig'), newline=''), strict=True)
        headers = next(reader, [])
        if not headers or len(headers) > MAX_COLUMNS or any(not h.strip() for h in headers):
            raise ValueError('CSV must have a header with 1–50 named columns.')
        rows = []
        for row in reader:
            if not row:
                continue
            if len(row) != len(headers):
                raise ValueError('Each row must have the same number of fields as the header.')
            rows.append(row)
            if len(rows) > MAX_ROWS:
                raise ValueError('CSV files may contain at most 10,000 data rows.')
    except (UnicodeError, csv.Error) as exc:
        raise ValueError('Use a valid UTF-8 CSV file.') from exc

    summaries = []
    for i, header in enumerate(headers):
        values = [row[i].strip() for row in rows if row[i].strip()]
        if not values:
            continue
        try:
            numbers = [float(value) for value in values]
        except ValueError:
            continue
        if not all(math.isfinite(n) and abs(n) <= 1e100 for n in numbers):
            continue
        total = math.fsum(numbers)
        summaries.append({'column': header, 'count': len(numbers),
                          'total': format(total, ',.2f'),
                          'average': format(total / len(numbers), ',.2f')})
    return {'headers': headers, 'rows': rows[:PREVIEW_ROWS], 'row_count': len(rows),
            'column_count': len(headers), 'summaries': summaries}
