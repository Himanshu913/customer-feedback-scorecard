
from datetime import datetime

# Allowed feedback channels
ALLOWED_CHANNELS = [
    "Website",
    "Email",
    "WhatsApp",
    "Phone",
    "Google Form"
]


def clean_text(text):
    """
    Remove unnecessary spaces
    from the beginning and end.
    Also normalize multiple spaces.
    """

    if not isinstance(text, str):
        return ""

    return " ".join(text.split())


def validate_feedback(data, conn):
    """
    Validate all feedback form fields.
    Returns cleaned data and errors.
    """

    errors = {}

    # Get values from form
    customer_id = clean_text(data.get("customer_id", ""))
    rating = clean_text(data.get("rating", ""))
    feedback_date = clean_text(data.get("feedback_date", ""))
    channel = clean_text(data.get("channel", ""))
    comment = clean_text(data.get("comment", ""))

    # 1. Customer ID validation
    if not customer_id:
        errors["customer_id"] = "Customer ID is required."

    else:
        customer = conn.execute(
            "SELECT customer_id FROM customers WHERE customer_id = ?",
            (customer_id,)
        ).fetchone()

        if customer is None:
            errors["customer_id"] = "Customer ID does not exist."

    # 2. Rating validation
    valid_rating = None

    try:
        valid_rating = int(rating)

        if valid_rating < 1 or valid_rating > 5:
            errors["rating"] = "Rating must be between 1 and 5."

    except (ValueError, TypeError):
        errors["rating"] = "Rating must be a whole number."

    # 3. Date validation
    try:
        datetime.strptime(feedback_date, "%Y-%m-%d")

    except ValueError:
        errors["feedback_date"] = "Enter a valid date in YYYY-MM-DD format."

    # 4. Channel validation
    if channel not in ALLOWED_CHANNELS:
        errors["channel"] = "Please select a valid channel."

    # 5. Comment validation
    if not comment:
        errors["comment"] = "Feedback comment is required."

    elif len(comment) > 1000:
        errors["comment"] = "Comment cannot exceed 1000 characters."

    cleaned_data = {
        "customer_id": customer_id,
        "rating": valid_rating,
        "feedback_date": feedback_date,
        "channel": channel,
        "comment": comment
    }

    return cleaned_data, errors
