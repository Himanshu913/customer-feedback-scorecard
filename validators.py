from datetime import datetime

from email_validator import EmailNotValidError, validate_email

# Allowed feedback channels
ALLOWED_CHANNELS = ["Website", "Email", "WhatsApp", "Phone", "Google Form"]


def clean_text(text):
    """
    Remove unnecessary spaces from text.
    Also normalize multiple spaces into one.
    """

    if not isinstance(text, str):
        return ""

    return " ".join(text.split())


def validate_feedback(data, conn):
    """
    Validate feedback for both:
    1. Existing customer
    2. New customer

    CSV imports and old edit forms will continue
    to work as existing-customer submissions.
    """

    errors = {}

    # Read customer workflow
    customer_mode = clean_text(data.get("customer_mode", "existing")).lower()

    if not customer_mode:
        customer_mode = "existing"

    customer_id = clean_text(data.get("customer_id", ""))

    customer_name = clean_text(data.get("new_customer_name", ""))

    customer_email = clean_text(data.get("new_customer_email", "")).lower()

    # Read feedback fields
    rating = clean_text(data.get("rating", ""))
    feedback_date = clean_text(data.get("feedback_date", ""))
    channel = clean_text(data.get("channel", ""))
    comment = clean_text(data.get("comment", ""))

    # --------------------------------
    # 1. Customer validation
    # --------------------------------

    if customer_mode == "existing":
        if not customer_id:
            errors["customer_id"] = "Please select an existing customer."

        else:
            customer = conn.execute(
                """
                SELECT customer_id
                FROM customers
                WHERE customer_id = ?
                """,
                (customer_id,),
            ).fetchone()

            if customer is None:
                errors["customer_id"] = "Customer ID does not exist."

    elif customer_mode == "new":
        # Validate new customer name
        if not customer_name:
            errors["new_customer_name"] = "Customer name is required."

        elif len(customer_name) < 2:
            errors["new_customer_name"] = (
                "Customer name must contain at least 2 characters."
            )

        elif len(customer_name) > 100:
            errors["new_customer_name"] = "Customer name cannot exceed 100 characters."

        # Validate new customer email
        if not customer_email:
            errors["new_customer_email"] = "Customer email is required."

        else:
            try:
                validated_email = validate_email(
                    customer_email,
                    check_deliverability=False,
                )

                customer_email = validated_email.normalized.lower()

            except EmailNotValidError:
                errors["new_customer_email"] = "Enter a valid email address."

        # Check duplicate email only when email is valid
        if customer_email and "new_customer_email" not in errors:
            existing_email = conn.execute(
                """
                SELECT customer_id
                FROM customers
                WHERE LOWER(email) = ?
                """,
                (customer_email,),
            ).fetchone()

            if existing_email:
                errors["new_customer_email"] = (
                    "This email is already registered. "
                    "Please select the existing customer."
                )

    else:
        errors["customer_mode"] = "Please select a valid customer option."

    # --------------------------------
    # 2. Rating validation
    # --------------------------------

    valid_rating = None

    try:
        valid_rating = int(rating)

        if valid_rating < 1 or valid_rating > 5:
            errors["rating"] = "Rating must be between 1 and 5."

    except (ValueError, TypeError):
        errors["rating"] = "Rating must be a whole number."

    # --------------------------------
    # 3. Feedback date validation
    # --------------------------------

    try:
        parsed_date = datetime.strptime(feedback_date, "%Y-%m-%d")

        if parsed_date.strftime("%Y-%m-%d") != feedback_date:
            raise ValueError

    except (ValueError, TypeError):
        errors["feedback_date"] = "Enter a valid date in YYYY-MM-DD format."

    # --------------------------------
    # 4. Channel validation
    # --------------------------------

    if channel not in ALLOWED_CHANNELS:
        errors["channel"] = "Please select a valid channel."

    # --------------------------------
    # 5. Comment validation
    # --------------------------------

    if not comment:
        errors["comment"] = "Feedback comment is required."

    elif len(comment) > 1000:
        errors["comment"] = "Comment cannot exceed 1000 characters."

    # --------------------------------
    # 6. Return cleaned data
    # --------------------------------

    cleaned_data = {
        "customer_mode": customer_mode,
        "customer_id": customer_id,
        "new_customer_name": customer_name,
        "new_customer_email": customer_email,
        "rating": valid_rating,
        "feedback_date": feedback_date,
        "channel": channel,
        "comment": comment,
    }

    return cleaned_data, errors
