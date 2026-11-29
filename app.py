
import os
from pathlib import Path

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    send_file,
)
from werkzeug.utils import secure_filename

from database import (
    initialize_database,
    insert_sample_customers,
    get_connection,
)
from validators import ALLOWED_CHANNELS

from feedback_service import (
    create_feedback,
    get_feedback_by_id,
    update_feedback,
    delete_feedback as delete_feedback_service,
    get_filtered_feedback,
    get_follow_up_feedback,
    update_feedback_status,
)

from reports import (
    get_dashboard_stats,
    get_rating_summary,
    get_channel_summary,
    get_monthly_summary,
)

from csv_service import (
    process_csv,
    export_feedback_csv,
    export_follow_up_csv,
)


app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "development-only-secret-key-change-before-deployment",
)


# Initialize database and insert sample customers
initialize_database()
insert_sample_customers()


def get_customers():

    conn = get_connection()

    try:
        return conn.execute("""
            SELECT customer_id, customer_name
            FROM customers
            ORDER BY customer_name
        """).fetchall()

    finally:
        conn.close()


@app.route("/")
def home():

    return render_template(
        "dashboard.html",
        stats=get_dashboard_stats(),
        rating_summary=get_rating_summary(),
        channel_summary=get_channel_summary(),
        monthly_summary=get_monthly_summary()
    )


@app.route("/submit", methods=["GET", "POST"])
def submit_feedback():

    customers = get_customers()

    if request.method == "POST":

        success, result = create_feedback(request.form)

        if success:

            flash(result, "success")

            return redirect(url_for("feedback_register"))

        for field, error in result.items():

            flash(f"{field}: {error}", "danger")

    return render_template(
        "submit_feedback.html",
        customers=customers,
        channels=ALLOWED_CHANNELS,
        edit_mode=False
    )


@app.route("/feedback")
def feedback_register():

    filters = {
        "search": request.args.get("search", "").strip(),
        "rating": request.args.get("rating", "").strip(),
        "channel": request.args.get("channel", "").strip(),
        "start_date": request.args.get("start_date", "").strip(),
        "end_date": request.args.get("end_date", "").strip()
    }

    try:

        records = get_filtered_feedback(**filters)

    except ValueError as error:

        flash(str(error), "danger")

        return redirect(url_for("feedback_register"))

    return render_template(
        "feedback_register.html",
        records=records,
        filters=filters,
        channels=ALLOWED_CHANNELS
    )


@app.route("/export-feedback")
def export_feedback():

    filters = {
        "search": request.args.get("search", "").strip(),
        "rating": request.args.get("rating", "").strip(),
        "channel": request.args.get("channel", "").strip(),
        "start_date": request.args.get("start_date", "").strip(),
        "end_date": request.args.get("end_date", "").strip()
    }

    try:

        file_data = export_feedback_csv(filters)

    except ValueError as error:

        flash(str(error), "danger")

        return redirect(url_for("feedback_register"))

    return send_file(
        file_data,
        mimetype="text/csv; charset=utf-8",
        as_attachment=True,
        download_name="filtered_feedback.csv"
    )


@app.route("/delete/<int:feedback_id>", methods=["POST"])
def delete_feedback(feedback_id):

    success, message = delete_feedback_service(feedback_id)

    flash(
        message,
        "success" if success else "danger"
    )

    return redirect(url_for("feedback_register"))


@app.route("/edit/<int:feedback_id>", methods=["GET", "POST"])
def edit_feedback(feedback_id):

    db_record = get_feedback_by_id(feedback_id)

    if db_record is None:

        flash("Feedback record not found.", "danger")

        return redirect(url_for("feedback_register"))

    record = dict(db_record)

    customers = get_customers()

    if request.method == "POST":

        success, result = update_feedback(
            feedback_id,
            request.form
        )

        if success:

            flash(result, "success")

            return redirect(url_for("feedback_register"))

        for field, error in result.items():

            flash(f"{field}: {error}", "danger")

        record = request.form

    return render_template(
        "submit_feedback.html",
        customers=customers,
        channels=ALLOWED_CHANNELS,
        record=record,
        edit_mode=True
    )


@app.route("/import", methods=["GET", "POST"])
def import_csv():

    if request.method == "POST":

        uploaded_file = request.files.get("csv_file")

        if uploaded_file is None or not uploaded_file.filename:

            flash("Please select a CSV file.", "danger")

            return redirect(url_for("import_csv"))

        filename = secure_filename(uploaded_file.filename)

        if not filename.lower().endswith(".csv"):

            flash("Only CSV files are allowed.", "danger")

            return redirect(url_for("import_csv"))

        try:

            result = process_csv(uploaded_file)

            if not result.get("success"):

                flash(
                    result.get("message", "CSV could not be processed."),
                    "danger"
                )

                return redirect(url_for("import_csv"))

            return render_template(
                "import_csv.html",
                result=result
            )

        except Exception:

            app.logger.exception("CSV import failed")

            flash(
                "CSV processing failed. Check the CSV format and encoding.",
                "danger"
            )

            return redirect(url_for("import_csv"))

    return render_template("import_csv.html")


@app.route("/download-invalid")
def download_invalid():

    report_path = (
        Path(__file__).resolve().parent
        / "exports"
        / "invalid_rows_latest.csv"
    )

    if not report_path.exists():

        flash(
            "Invalid records report not found. Import a CSV file first.",
            "danger"
        )

        return redirect(url_for("import_csv"))

    return send_file(
        report_path,
        mimetype="text/csv; charset=utf-8",
        as_attachment=True,
        download_name="invalid_feedback_records.csv"
    )


@app.route("/follow-up")
def follow_up():

    status = request.args.get("status", "").strip()

    try:

        records = get_follow_up_feedback(status)

    except ValueError as error:

        flash(str(error), "danger")

        return redirect(url_for("follow_up"))

    return render_template(
        "follow_up.html",
        records=records,
        selected_status=status
    )


@app.route(
    "/follow-up/<int:feedback_id>/status",
    methods=["POST"]
)
def change_follow_up_status(feedback_id):

    new_status = request.form.get(
        "review_status", ""
    ).strip()

    success, message = update_feedback_status(
        feedback_id,
        new_status
    )

    flash(
        message,
        "success" if success else "danger"
    )

    return redirect(
        url_for(
            "follow_up",
            status=request.form.get("current_filter", "")
        )
    )


@app.route("/export-follow-up")
def export_follow_up():

    status = request.args.get("status", "").strip()

    try:

        file_data = export_follow_up_csv(status)

    except ValueError as error:

        flash(str(error), "danger")

        return redirect(url_for("follow_up"))

    return send_file(
        file_data,
        mimetype="text/csv; charset=utf-8",
        as_attachment=True,
        download_name="low_rating_follow_up.csv"
    )


if __name__ == "__main__":

    app.run(
        debug=os.environ.get("FLASK_DEBUG") == "1"
    )
