# Customer Feedback Collection & Scorecard

A web-based application built using Python, Flask, SQLite, Pandas, HTML, CSS, and JavaScript to collect, manage, validate, and analyze customer feedback.

## 🚀 Live Application

**Live Website:** https://customer-feedback-scorecard.onrender.com

**GitHub Repository:** https://github.com/Himanshu913/customer-feedback-scorecard

## 📌 Project Overview

The Customer Feedback Collection & Scorecard system helps businesses collect customer feedback through manual form submissions and CSV file uploads.

The application stores feedback records in an SQLite database and generates dashboards and scorecards to understand customer satisfaction across different channels and months.

It also identifies duplicate and invalid records and helps track low-rating feedback for follow-up.

## ✨ Key Features

- Manual customer feedback submission.
- Bulk feedback import using CSV files.
- Customer ID validation.
- Rating validation (1–5).
- Date and channel validation.
- Required comment validation.
- Duplicate feedback detection.
- Automatic whitespace cleaning.
- Feedback register with search and filters.
- Edit and delete feedback records.
- Dashboard with total feedback and rating summaries.
- Channel-wise and month-wise scorecards.
- Low-rating feedback follow-up.
- Follow-up status management.
- CSV export of feedback records.
- Downloadable invalid records report.
- SQLite database integration.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| SQLite | Database management |
| Pandas | CSV processing and analysis |
| HTML | Web page structure |
| CSS | Styling |
| JavaScript | Frontend interactions |
| Gunicorn | Production application server |
| Render | Cloud deployment |

## 📂 Project Structure

```text
customer_feedback_scorecard/
│
├── app.py
├── database.py
├── validators.py
├── feedback_service.py
├── csv_service.py
├── reports.py
├── requirements.txt
├── .python-version
├── README.md
├── .gitignore
│
├── database/
│   └── README.md
│
├── docs/
│   ├── database_schema.md
│   ├── test_cases.md
│   ├── ER_Diagram.md
│   └── screenshots/
│
├── sample_data/
│   └── sample_feedback.csv
│
├── static/
│   └── css/
│       └── style.css

│
├── templates/
│
├── tests/
│   └── test_app.py
│
└── exports/
```

## 💻 Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Himanshu913/customer-feedback-scorecard.git
```

### 2. Open the project folder

```bash
cd customer-feedback-scorecard
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

For Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python app.py
```

Open the following address in your browser:

```text
http://127.0.0.1:5000
```

## 📥 CSV Import Format

A sample CSV file is available in:

`sample_data/sample_feedback.csv`

The CSV file must contain these columns:

- customer_id
- rating
- feedback_date
- channel
- comment

The application validates uploaded records and separates valid, invalid, and duplicate records.

## 🗄️ Database

The application uses SQLite with three main tables:

- **customers:** Stores customer information.
- **feedback:** Stores feedback submissions.
- **import_logs:** Stores CSV import summaries.

The database file `feedback.db` is automatically created when the application initializes the database.

The generated database file is excluded from GitHub through `.gitignore`.

## 📊 Reports and Scorecards

The application provides:

- Total feedback submissions.
- Average customer rating.
- Rating-wise summary.
- Channel-wise average rating.
- Monthly feedback summary.
- Low-rating follow-up records.
- Feedback and follow-up CSV exports.

## 🧪 Testing

Functional testing has been performed for:

- Manual feedback submission.
- Duplicate feedback detection.
- Input validation.
- CSV import.
- Invalid records reporting.
- Search and filtering.
- Dashboard and scorecards.
- CSV export.
- Edit and delete operations.
- Follow-up status updates.

Detailed test scenarios are available in:

`docs/test_cases.md`

## 📸 Project Screenshots

The following screenshots demonstrate the application's main features and workflows.

### Application Dashboard
![Dashboard](docs/screenshots/01_dashboard.png)

### Feedback Submission
![Feedback Submission](docs/screenshots/02_submit_feedback.png)

### Feedback Register
![Feedback Register](docs/screenshots/03_feedback_register.png)

### CSV Import
![CSV Import](docs/screenshots/04_csv_import.png)

### Invalid Records Report
![Invalid Records](docs/screenshots/05_invalid_records.png)

### Follow-up Management
![Follow-up](docs/screenshots/06_follow_up.png)

### Scorecards
![Scorecards](docs/screenshots/07_scorecard.png)

### GitHub Repository
![GitHub Repository](docs/screenshots/08_github.png)

### Live Website
![Live Website](docs/screenshots/09_live_website.png)


`docs/screenshots/`

They include the dashboard, feedback form, feedback register, CSV import, invalid records, follow-up, scorecards, GitHub repository, and live website.

## 🌐 Deployment

The application is deployed using **Render**.

Live URL:

https://customer-feedback-scorecard.onrender.com

**Note:** The free hosting service may go to sleep after inactivity. The first request can take some time to load. Its local filesystem is ephemeral, so SQLite data and generated files may be lost after certain restarts or redeployments. For durable production storage, a persistent database is recommended.

## 🔮 Future Improvements

- User authentication and role-based access.
- Improved reporting and visualization.
- Pagination for large feedback records.
- Persistent cloud database integration.
- Automated deployment and testing.

## 👨‍💻 Author

**Himanshu**

GitHub: https://github.com/Himanshu913

## 🎯 Project Purpose

Developed as an educational project to demonstrate practical skills in Python, Flask, SQLite, Pandas, data validation, CSV processing, reporting, and web application deployment.

## 🎥 Project Demo Video

A complete 8-10 minute demonstration of the Customer Feedback Collection & Scorecard application.

**Watch Project Demo:** [Click here to watch the video](https://drive.google.com/file/d/1ZDK7ir60vAc6B2n-auErjmwaNQYKYhHr/view?usp=drive_link)