import os
from datetime import date
from pathlib import Path

from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    send_file,
    session,
    url_for,
)
from flask_wtf.csrf import CSRFProtect
from werkzeug.utils import secure_filename

from csv_service import (
    export_feedback_csv,
    export_follow_up_csv,
    process_csv,
)
from database import (
    get_connection,
    initialize_database,
    insert_sample_customers,
)
from feedback_service import (
    create_feedback,
    get_feedback_by_id,
    get_filtered_feedback,
    get_follow_up_feedback,
    update_feedback,
    update_feedback_status,
)
from feedback_service import delete_feedback as delete_feedback_service
from reports import (
    get_channel_summary,
    get_dashboard_stats,
    get_monthly_summary,
    get_rating_summary,
)
from validators import ALLOWED_CHANNELS

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
secret_key = os.environ.get("SECRET_KEY")

if not secret_key:
    if os.environ.get("RENDER"):
        raise RuntimeError("SECRET_KEY must be configured on Render.")

    secret_key = os.urandom(32)

app.config["SECRET_KEY"] = secret_key

csrf = CSRFProtect(app)

# Initialize database and insert sample customers
initialize_database()
insert_sample_customers()


def get_customers():

    conn = get_connection()

    try:
        return conn.execute("""
            SELECT
                customer_id,
                customer_name,
                email
            FROM customers
            GROUP BY customer_id
            ORDER BY customer_id ASC
        """).fetchall()

    finally:
        conn.close()


def validate_feedback_date(feedback_date):

    try:
        selected_date = date.fromisoformat(feedback_date)

    except (TypeError, ValueError):
        return "Please enter a valid feedback date."

    if selected_date > date.today():
        return "Future date is not allowed. Please select today or a past date."

    return None


@app.errorhandler(413)
def file_too_large(error):
    flash("File size cannot exceed 5 MB.", "danger")
    return redirect(url_for("import_csv"))


@app.route("/")
def home():

    return render_template(
        "dashboard.html",
        stats=get_dashboard_stats(),
        customers=get_customers(),
        rating_summary=get_rating_summary(),
        channel_summary=get_channel_summary(),
        monthly_summary=get_monthly_summary(),
    )


@app.route("/submit", methods=["GET", "POST"])
def submit_feedback():

    customers = get_customers()

    if request.method == "POST":
        form_data = request.form

        date_error = validate_feedback_date(form_data.get("feedback_date", "").strip())

        if date_error:
            flash(date_error, "danger")

            return render_template(
                "submit_feedback.html",
                customers=customers,
                channels=ALLOWED_CHANNELS,
                record=form_data,
                edit_mode=False,
                today=date.today().isoformat(),
            )

        success, result = create_feedback(form_data)

        if success:
            flash(result, "success")

            return redirect(url_for("feedback_register"))

        for field, error in result.items():
            flash(f"{field}: {error}", "danger")

        return render_template(
            "submit_feedback.html",
            customers=customers,
            channels=ALLOWED_CHANNELS,
            record=form_data,
            edit_mode=False,
            today=date.today().isoformat(),
        )

    return render_template(
        "submit_feedback.html",
        customers=customers,
        channels=ALLOWED_CHANNELS,
        record={},
        edit_mode=False,
        today=date.today().isoformat(),
    )


@app.route("/feedback")
def feedback_register():

    filters = {
        "search": request.args.get("search", "").strip(),
        "rating": request.args.get("rating", "").strip(),
        "channel": request.args.get("channel", "").strip(),
        "start_date": request.args.get("start_date", "").strip(),
        "end_date": request.args.get("end_date", "").strip(),
    }

    try:
        records = get_filtered_feedback(**filters)

    except ValueError as error:
        flash(str(error), "danger")

        return redirect(url_for("feedback_register"))

    return render_template(
        "feedback_register.html",
        records=records,
        customers=get_customers(),
        filters=filters,
        channels=ALLOWED_CHANNELS,
    )


@app.route("/export-feedback")
def export_feedback():

    filters = {
        "search": request.args.get("search", "").strip(),
        "rating": request.args.get("rating", "").strip(),
        "channel": request.args.get("channel", "").strip(),
        "start_date": request.args.get("start_date", "").strip(),
        "end_date": request.args.get("end_date", "").strip(),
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
        download_name="filtered_feedback.csv",
    )


@app.route("/delete/<int:feedback_id>", methods=["POST"])
def delete_feedback(feedback_id):

    success, message = delete_feedback_service(feedback_id)

    flash(message, "success" if success else "danger")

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
        date_error = validate_feedback_date(
            request.form.get("feedback_date", "").strip()
        )

        if date_error:
            flash(date_error, "danger")
            record = request.form

        else:
            success, result = update_feedback(feedback_id, request.form)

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
        edit_mode=True,
        feedback_id=feedback_id,
        today=date.today().isoformat(),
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
                flash(result.get("message", "CSV could not be processed."), "danger")

                return redirect(url_for("import_csv"))

            # Show successful upload message
            flash(
                result.get("message", "CSV uploaded and processed successfully!"),
                "success",
            )

            session["invalid_report"] = result["report_filename"]

            return render_template("import_csv.html", result=result)

        except Exception:
            app.logger.exception("CSV import failed")

            flash("CSV processing failed. Check the CSV format and encoding.", "danger")

            return redirect(url_for("import_csv"))

    return render_template("import_csv.html")


@app.route("/download-invalid")
def download_invalid():

    filename = session.get("invalid_report")

    if not filename:
        flash("Invalid records report not found. Import a CSV file first.", "danger")
        return redirect(url_for("import_csv"))

    report_path = Path(__file__).resolve().parent / "exports" / filename

    if not report_path.is_file():
        flash("Report expired or not found. Please import the CSV again.", "danger")
        return redirect(url_for("import_csv"))

    return send_file(
        report_path,
        mimetype="text/csv; charset=utf-8",
        as_attachment=True,
        download_name="invalid_feedback_records.csv",
    )


@app.route("/follow-up")
def follow_up():

    status = request.args.get("status", "").strip()

    try:
        records = get_follow_up_feedback(status)

    except ValueError as error:
        flash(str(error), "danger")

        return redirect(url_for("follow_up"))

    return render_template("follow_up.html", records=records, selected_status=status)


@app.route("/follow-up/<int:feedback_id>/status", methods=["POST"])
def change_follow_up_status(feedback_id):

    new_status = request.form.get("review_status", "").strip()

    success, message = update_feedback_status(feedback_id, new_status)

    flash(message, "success" if success else "danger")

    return redirect(url_for("follow_up", status=request.form.get("current_filter", "")))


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
        download_name="low_rating_follow_up.csv",
    )


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
