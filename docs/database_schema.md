
# Database Schema
## Customer Feedback Collection & Scorecard

The project uses SQLite as its relational database.

Database file:
`database/feedback.db`

The database contains three tables:

1. customers
2. feedback
3. import_logs

---

## 1. Customers Table

Stores customer information.

| Column | Data Type | Constraint | Description |
|---|---|---|---|
| customer_id | TEXT | PRIMARY KEY | Unique customer ID |
| customer_name | TEXT | NOT NULL | Customer name |
| email | TEXT | NOT NULL, UNIQUE | Customer email |

## 2. Feedback Table

Stores customer feedback submissions.

| Column | Data Type | Constraint | Description |
|---|---|---|---|
| feedback_id | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique feedback ID |
| customer_id | TEXT | NOT NULL, FOREIGN KEY | Customer reference |
| rating | INTEGER | NOT NULL, CHECK (1–5) | Customer rating |
| feedback_date | TEXT | NOT NULL | Feedback date |
| channel | TEXT | NOT NULL | Feedback submission channel |
| comment | TEXT | NOT NULL | Customer comment |
| review_status | TEXT | DEFAULT 'Pending' | Follow-up status |

### Foreign Key

`feedback.customer_id` references `customers.customer_id`.

This ensures that feedback belongs to an existing customer.

## 3. Import Logs Table

Stores CSV import activity.

| Column | Data Type | Constraint | Description |
|---|---|---|---|
| import_id | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique import ID |
| filename | TEXT | NOT NULL | Uploaded CSV filename |
| total_rows | INTEGER | NOT NULL | Total CSV rows |
| valid_rows | INTEGER | NOT NULL | Valid rows |
| invalid_rows | INTEGER | NOT NULL | Invalid rows |
| duplicate_rows | INTEGER | NOT NULL | Duplicate rows |
| imported_at | TEXT | DEFAULT CURRENT_TIMESTAMP | Import timestamp |

---

## Table Relationships

- One customer can have multiple feedback records.
- Each feedback record belongs to one customer.
- Import logs store CSV import summaries independently.

## ER Diagram

```mermaid
erDiagram
    CUSTOMERS ||--o{ FEEDBACK : submits

    CUSTOMERS {
        TEXT customer_id PK
        TEXT customer_name
        TEXT email
    }

    FEEDBACK {
        INTEGER feedback_id PK
        TEXT customer_id FK
        INTEGER rating
        TEXT feedback_date
        TEXT channel
        TEXT comment
        TEXT review_status
    }

    IMPORT_LOGS {
        INTEGER import_id PK
        TEXT filename
        INTEGER total_rows
        INTEGER valid_rows
        INTEGER invalid_rows
        INTEGER duplicate_rows
        TEXT imported_at
    }
```

## Database Constraints

1. Customer ID must be unique.
2. Customer email must be unique.
3. Feedback rating must be between 1 and 5.
4. Feedback must reference an existing customer.
5. Required fields cannot be NULL.
6. Feedback review status defaults to Pending.

## Conclusion

SQLite provides persistent storage for customer and feedback records. Foreign key constraints maintain the relationship between customers and feedback.
