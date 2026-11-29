# Customer Feedback Collection & Scorecard

A web-based application built using **Python, Flask, SQLite, Pandas, HTML, CSS, and JavaScript** to collect, manage, analyze, and track customer feedback.

## 1. Project Overview

The Customer Feedback Collection & Scorecard system helps businesses collect customer feedback through a manual form or CSV file upload.

It stores feedback records in an SQLite database and generates useful scorecards to understand customer satisfaction across different channels and months.

## 2. Key Features

- Manual customer feedback submission.
- Bulk feedback import using CSV files.
- Customer ID validation.
- Rating validation (1–5).
- Date and channel validation.
- Required comment validation.
- Duplicate feedback detection.
- Feedback register with search and filters.
- Edit and delete feedback records.
- Dashboard with total feedback and rating summary.
- Channel-wise and month-wise scorecards.
- Low-rating feedback follow-up.
- CSV export of feedback records.
- Downloadable invalid records report.
- SQLite database for persistent storage.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| SQLite | Database |
| Pandas | CSV processing and analysis |
| HTML | Web page structure |
| CSS | Web page styling |
| JavaScript | Frontend interactions |

## 4. Project Structure

```text
customer_feedback_scorecard/
│
├── app.py
├── database.py
├── validators.py
├── feedback_service.py
├── csv_service.py
├── reports.py
│
├── database/
│   └── feedback.db
│
├── docs/
│   ├── database_schema.md
│   └── test_cases.md
│
├── exports/
│   └── invalid_rows_latest.csv
│
├── sample_data/
│   └── sample_feedback.csv
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
│
├── templates/
│
├── tests/
│   └── test_app.py
│
├── requirements.txt
├── README.md
└── .gitignore
```

## 5. Installation and Setup

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### Step 2: Open the project folder

```bash
cd customer_feedback_scorecard
```

### Step 3: Create a virtual environment

```bash
python -m venv .venv
```

### Step 4: Activate virtual environment

For Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 5: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Run the application

```bash
python app.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

## 6. CSV Import Format

The sample CSV file is available inside the `sample_data` folder.

The feedback CSV should contain the required fields:

- Customer ID
- Rating
- Date
- Channel
- Comment

Use the provided sample CSV to test the import functionality.

## 7. Database

The application uses SQLite for persistent storage.

Feedback and customer records are stored in the database. Dashboard figures and scorecards are generated from stored records rather than hardcoded values.

## 8. Testing

Functional testing has been performed for:

- Manual feedback submission.
- Duplicate detection.
- Input validation.
- CSV import.
- Search and filtering.
- Dashboard.
- CSV export.
- Invalid records report.
- Edit and delete operations.
- Database persistence after application restart.

Detailed test cases are available in:

`docs/test_cases.md`

## 9. Project Documentation

- Database schema: `docs/database_schema.md`
- Test cases: `docs/test_cases.md`
- Sample CSV: `sample_data/sample_feedback.csv`

## 10. Future Improvements

- User authentication and role-based access.
- Improved reporting and visualization.
- Pagination for large feedback records.
- Deployment on a cloud hosting platform.

## 11. Author

Himanshu

## 12. License

This project is developed for educational and learning purposes.
