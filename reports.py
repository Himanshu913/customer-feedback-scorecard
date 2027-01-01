from database import get_connection


# 1. Dashboard ke basic statistics
def get_dashboard_stats():

    conn = get_connection()

    try:
        result = conn.execute("""
            SELECT
                COUNT(*) AS total_feedback,
                ROUND(AVG(rating), 2) AS average_rating
            FROM feedback
        """).fetchone()

        total_customers = conn.execute("""
            SELECT COUNT(*) AS total
            FROM customers
        """).fetchone()["total"]

        low_rating = conn.execute("""
            SELECT COUNT(*) AS total
            FROM feedback
            WHERE rating <= 2
        """).fetchone()["total"]

        return {
            "total_customers": total_customers,
            "total_feedback": result["total_feedback"],
            "average_rating": result["average_rating"] or 0,
            "low_rating": low_rating,
        }

    finally:
        conn.close()


# 2. Rating-wise feedback count
def get_rating_summary():

    conn = get_connection()

    try:
        result = conn.execute("""
            SELECT
                rating,
                COUNT(*) AS total
            FROM feedback
            GROUP BY rating
            ORDER BY rating DESC
        """).fetchall()

        return result

    finally:
        conn.close()


# 3. Channel-wise scorecard
def get_channel_summary():

    conn = get_connection()

    try:
        result = conn.execute("""
            SELECT
                channel,
                COUNT(*) AS total_feedback,
                ROUND(AVG(rating), 2) AS average_rating
            FROM feedback
            GROUP BY channel
            ORDER BY total_feedback DESC
        """).fetchall()

        return result

    finally:
        conn.close()


# 4. Month-wise scorecard
def get_monthly_summary():

    conn = get_connection()

    try:
        result = conn.execute("""
            SELECT
                strftime('%Y-%m', feedback_date) AS month,
                COUNT(*) AS total_feedback,
                ROUND(AVG(rating), 2) AS average_rating
            FROM feedback
            GROUP BY strftime('%Y-%m', feedback_date)
            ORDER BY month DESC
        """).fetchall()

        return result

    finally:
        conn.close()


# 5. Low-rating feedback (1 or 2 stars)
def get_low_rating_feedback():

    conn = get_connection()

    try:
        result = conn.execute("""
            SELECT
                feedback.feedback_id,
                feedback.customer_id,
                customers.customer_name,
                feedback.rating,
                feedback.feedback_date,
                feedback.channel,
                feedback.comment,
                feedback.review_status
            FROM feedback
            JOIN customers
                ON feedback.customer_id = customers.customer_id
            WHERE feedback.rating <= 2
            ORDER BY feedback.feedback_date DESC
        """).fetchall()

        return result

    finally:
        conn.close()
