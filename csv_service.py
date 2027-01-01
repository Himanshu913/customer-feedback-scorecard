import csv
import io
from pathlib import Path
from uuid import uuid4

import pandas as pd

from database import get_connection
from feedback_service import (
    create_feedback,
    get_filtered_feedback,
    get_follow_up_feedback,
)

# Project folders
BASE_DIR = Path(__file__).resolve().parent
EXPORT_FOLDER = BASE_DIR / "exports"

EXPORT_FOLDER.mkdir(exist_ok=True)


# Required CSV columns
REQUIRED_COLUMNS = ["customer_id", "rating", "feedback_date", "channel", "comment"]


def safe_csv_value(value):
    """Prevent spreadsheet formula injection."""
    if not isinstance(value, str):
        return value

    if value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value

    return value


def process_csv(file):

    try:
        file.stream.seek(0)

        # Read uploaded CSV content
        csv_content = file.stream.read()

        if not csv_content:
            return {
                "success": False,
                "message": "CSV file is empty.",
            }

        # Decode UTF-8 CSV content
        decoded_content = csv_content.decode("utf-8-sig")

        # Read CSV while skipping blank lines
        reader = csv.reader(io.StringIO(decoded_content))

        # Find the first non-empty header row
        header = None

        for row in reader:
            if any(column.strip() for column in row):
                header = row
                break

        if not header:
            return {
                "success": False,
                "message": "CSV file is empty.",
            }

        # Normalize headers
        normalized_header = [str(column).strip().lower() for column in header]

        # Detect duplicate headers
        if len(normalized_header) != len(set(normalized_header)):
            return {
                "success": False,
                "message": "Duplicate CSV column names are not allowed.",
            }

        # Read CSV into DataFrame, ignoring blank lines
        df = pd.read_csv(
            io.StringIO(decoded_content),
            dtype=str,
            keep_default_na=False,
            skip_blank_lines=True,
        )

    except UnicodeDecodeError:
        return {
            "success": False,
            "message": "Invalid CSV encoding. Please upload a UTF-8 CSV file.",
        }

    except (csv.Error, pd.errors.ParserError):
        return {
            "success": False,
            "message": "Invalid CSV format.",
        }

    # Normalize column names
    df.columns = [str(column).strip().lower() for column in df.columns]

    # Check required columns
    missing_columns = [
        column for column in REQUIRED_COLUMNS if column not in df.columns
    ]

    if missing_columns:
        return {
            "success": False,
            "message": ("Missing columns: " + ", ".join(missing_columns)),
        }

    # Keep only required columns
    df = df[REQUIRED_COLUMNS]

    total_rows = len(df)

    valid_rows = 0
    invalid_rows = []
    duplicate_rows = 0

    # Process each row
    for index, row in df.iterrows():
        row_data = row.to_dict()

        success, result = create_feedback(row_data)

        if success:
            valid_rows += 1

        else:
            error_message = "; ".join(str(message) for message in result.values())

            if "duplicate" in result:
                duplicate_rows += 1

            invalid_rows.append(
                {
                    "row_number": index + 2,
                    "customer_id": row_data["customer_id"],
                    "rating": row_data["rating"],
                    "feedback_date": row_data["feedback_date"],
                    "channel": row_data["channel"],
                    "comment": row_data["comment"],
                    "error": error_message,
                }
            )

    invalid_count = len(invalid_rows)

    # Save rejected records to CSV
    report_filename = f"invalid_rows_{uuid4().hex}.csv"
    report_path = EXPORT_FOLDER / report_filename

    invalid_df = pd.DataFrame(
        invalid_rows,
        columns=[
            "row_number",
            "customer_id",
            "rating",
            "feedback_date",
            "channel",
            "comment",
            "error",
        ],
    )

    invalid_df = invalid_df.map(safe_csv_value)
    invalid_df.to_csv(report_path, index=False)

    # Save import log
    conn = get_connection()

    try:
        conn.execute(
            """
            INSERT INTO import_logs
            (
                filename,
                total_rows,
                valid_rows,
                invalid_rows,
                duplicate_rows
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                getattr(file, "filename", "uploaded.csv"),
                total_rows,
                valid_rows,
                invalid_count,
                duplicate_rows,
            ),
        )

        conn.commit()

    finally:
        conn.close()

    return {
        "success": True,
        "total_rows": total_rows,
        "valid_rows": valid_rows,
        "invalid_rows": invalid_count,
        "duplicate_rows": duplicate_rows,
        "invalid_records": invalid_rows,
        "report_filename": report_filename,
    }


def export_feedback_csv(filters):

    records = get_filtered_feedback(
        search=filters.get("search", ""),
        rating=filters.get("rating", ""),
        channel=filters.get("channel", ""),
        start_date=filters.get("start_date", ""),
        end_date=filters.get("end_date", ""),
    )

    output = io.StringIO()

    fieldnames = [
        "feedback_id",
        "customer_id",
        "customer_name",
        "rating",
        "feedback_date",
        "channel",
        "comment",
        "review_status",
    ]

    writer = csv.DictWriter(output, fieldnames=fieldnames)

    writer.writeheader()

    for record in records:
        writer.writerow({field: safe_csv_value(record[field]) for field in fieldnames})

    file_data = io.BytesIO(output.getvalue().encode("utf-8-sig"))

    file_data.seek(0)

    return file_data


def export_follow_up_csv(status=""):

    records = get_follow_up_feedback(status)

    output = io.StringIO()

    fieldnames = [
        "feedback_id",
        "customer_id",
        "customer_name",
        "rating",
        "feedback_date",
        "channel",
        "comment",
        "review_status",
    ]

    writer = csv.DictWriter(output, fieldnames=fieldnames)

    writer.writeheader()

    for record in records:
        writer.writerow({field: safe_csv_value(record[field]) for field in fieldnames})
    file_data = io.BytesIO(output.getvalue().encode("utf-8-sig"))

    file_data.seek(0)

    return file_data
