# Database ER Diagram

```mermaid
erDiagram
    CUSTOMERS ||--o{ FEEDBACK : submits

    CUSTOMERS {
        string customer_id PK
        string customer_name
        string email UK
    }

    FEEDBACK {
        int feedback_id PK
        string customer_id FK
        int rating
        string feedback_date
        string channel
        string comment
        string review_status
    }

    IMPORT_LOGS {
        int import_id PK
        string filename
        int total_rows
        int valid_rows
        int invalid_rows
        int duplicate_rows
        datetime imported_at
    }
```