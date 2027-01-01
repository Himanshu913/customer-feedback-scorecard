# Test Cases – Customer Feedback Collection & Scorecard

## Project Information

- Project Name: Customer Feedback Collection & Scorecard
- Testing Date: 1 January 2027
- Testing Type: Manual Functional Testing and Automated Testing
- Database: SQLite
- Deployment: Render

## 1. Live Application Manual Testing

A total of 103 manual test cases were executed against the deployed application.

| Test ID Range | Testing Category | Total Cases | Passed | Failed |
|---|---|---:|---:|---:|
| TC-01 – TC-08 | Application Startup and Navigation | 8 | 8 | 0 |
| TC-09 – TC-18 | New Customer Registration | 10 | 10 | 0 |
| TC-19 – TC-25 | Existing Customer Workflow | 7 | 7 | 0 |
| TC-26 – TC-40 | Feedback Validation | 15 | 15 | 0 |
| TC-41 – TC-48 | Duplicate Feedback and Database Integrity | 8 | 8 | 0 |
| TC-49 – TC-60 | Feedback Register, Search and Filters | 12 | 12 | 0 |
| TC-61 – TC-69 | Edit and Delete Feedback | 9 | 9 | 0 |
| TC-70 – TC-80 | CSV Import | 11 | 11 | 0 |
| TC-81 – TC-87 | CSV Export and Security | 7 | 7 | 0 |
| TC-88 – TC-96 | Dashboard, Scorecards and Follow-up | 9 | 9 | 0 |
| TC-97 – TC-103 | CSRF and Security Checks | 7 | 7 | 0 |
| **Total** | | **103** | **103** | **0** |

### Manual Testing Summary

- Total Test Cases: 103
- Passed: 103
- Failed: 0
- Blocked: 0

## 2. Automated Testing

Automated tests were executed using pytest.

| Test Category | Result |
|---|---|
| Total Automated Tests | 34 |
| Passed | 34 |
| Failed | 0 |

Command executed:

```bash
python -m pytest -v
```

Result:

```text
34 passed
```

## 3. Code Quality and Dependency Checks

| Check | Command | Result |
|---|---|---|
| Ruff Lint | `ruff check .` | PASS |
| Ruff Format | `ruff format --check .` | PASS |
| Dependency Check | `python -m pip check` | PASS |
| Git Whitespace Check | `git diff --check` | PASS |

## 4. Testing Coverage

The manual testing covered the following application features:

- Application startup and navigation
- New and existing customer workflows
- Customer and feedback validation
- Duplicate feedback detection
- Database integrity and persistence
- Feedback register and search
- Feedback filtering
- Feedback editing and deletion
- CSV import and validation
- CSV export and invalid record reporting
- Dashboard and scorecard calculations
- Low-rating follow-up workflow
- CSRF and security checks

## 5. Final Testing Summary

| Testing Type | Total | Passed | Failed |
|---|---:|---:|---:|
| Live Manual Testing | 103 | 103 | 0 |
| Automated Testing | 34 | 34 | 0 |
| **Combined** | **137** | **137** | **0** |

**Overall Result: PASS**

The application completed the reported manual and automated testing successfully.

**Note:** Manual testing results are documented based on the executed test checklist. Automated test results are based on the local pytest execution.