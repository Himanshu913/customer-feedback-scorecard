
import pandas as pd

import csv
import io

from pathlib import Path
from datetime import datetime

from feedback_service import create_feedback
from database import get_connection

from feedback_service import create_feedback, get_filtered_feedback
from feedback_service import get_follow_up_feedback

# Project folders
BASE_DIR = Path(__file__).resolve().parent
EXPORT_FOLDER = BASE_DIR / "exports"

EXPORT_FOLDER.mkdir(exist_ok=True)


# Required CSV columns
REQUIRED_COLUMNS = [
    "customer_id",
    "rating",
    "feedback_date",
    "channel",
    "comment"
]


def process_csv(file):

    # Read uploaded CSV
    df = pd.read_csv(
        file,
        dtype=str,
        keep_default_na=False
    )

    # Normalize column names
    df.columns = [
        str(column).strip().lower()
        for column in df.columns
    ]

    # Check required columns
    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        return {
            "success": False,
            "message": (
                "Missing columns: "
                + ", ".join(missing_columns)
            )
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

        # Reuse existing validation and database logic
        success, result = create_feedback(row_data)

        if success:

            valid_rows += 1

        else:

            # Collect error messages
            error_message = "; ".join(
                str(message)
                for message in result.values()
            )

            # Identify duplicate separately
            if "duplicate" in result:
                duplicate_rows += 1

            invalid_rows.append({
                "row_number": index + 2,
                "customer_id": row_data["customer_id"],
                "rating": row_data["rating"],
                "feedback_date": row_data["feedback_date"],
                "channel": row_data["channel"],
                "comment": row_data["comment"],
                "error": error_message
            })

    invalid_count = len(invalid_rows)

    # Save rejected records to CSV
    report_filename = "invalid_rows_latest.csv"

    report_path = EXPORT_FOLDER / report_filename

    pd.DataFrame(
        invalid_rows,
        columns=[
            "row_number",
            "customer_id",
            "rating",
            "feedback_date",
            "channel",
            "comment",
            "error"
        ]
    ).to_csv(report_path, index=False)

    # Save import log
    conn = get_connection()

    try:

        conn.execute("""
            INSERT INTO import_logs
            (
                filename,
                total_rows,
                valid_rows,
                invalid_rows,
                duplicate_rows
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            getattr(file, "filename", "uploaded.csv"),
            total_rows,
            valid_rows,
            invalid_count,
            duplicate_rows
        ))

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
        "report_filename": report_filename
    }


from feedback_service import get_filtered_feedback


def export_feedback_csv(filters):

    records = get_filtered_feedback(
        search=filters.get("search", ""),
        rating=filters.get("rating", ""),
        channel=filters.get("channel", ""),
        start_date=filters.get("start_date", ""),
        end_date=filters.get("end_date", "")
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
        "review_status"
    ]

    writer = csv.DictWriter(output, fieldnames=fieldnames)

    writer.writeheader()

    for record in records:
        writer.writerow({
            field: record[field]
            for field in fieldnames
        })

    file_data = io.BytesIO(
        output.getvalue().encode("utf-8-sig")
    )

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
        "review_status"
    ]

    writer = csv.DictWriter(
        output,
        fieldnames=fieldnames
    )

    writer.writeheader()

    for record in records:
        writer.writerow({
            field: record[field]
            for field in fieldnames
        })

    file_data = io.BytesIO(
        output.getvalue().encode("utf-8-sig")
    )

    file_data.seek(0)

    return file_data
