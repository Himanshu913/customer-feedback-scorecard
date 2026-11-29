
# Test Cases – Customer Feedback Collection & Scorecard

## Project Information
- Project Name: Customer Feedback Collection & Scorecard
- Testing Date: 28 November 2026
- Testing Type: Functional Testing
- Database: SQLite

## Test Results

| Test ID | Test Scenario | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| TC01 | Open Dashboard | Dashboard should load | Dashboard opened successfully | PASS |
| TC02 | Submit valid feedback | Feedback should be saved | Feedback submitted successfully | PASS |
| TC03 | Submit duplicate feedback | Duplicate should be detected | Duplicate warning displayed | PASS |
| TC04 | Submit rating greater than 5 | Validation error should appear | Warning displayed | PASS |
| TC05 | Submit invalid Customer ID | Invalid customer warning | Warning displayed | PASS |
| TC06 | Submit empty comment | Feedback should not be saved | Required validation worked | PASS |
| TC07 | Import CSV file | CSV should be processed | CSV import processed | PASS |
| TC08 | Search feedback | Matching records should appear | Search worked | PASS |
| TC09 | Apply filters | Filtered records should appear | Filters worked | PASS |
| TC10 | Export feedback CSV | CSV should download | CSV downloaded successfully | PASS |
| TC11 | Download invalid records | Invalid CSV should download | CSV downloaded successfully | PASS |
| TC12 | Edit feedback | Updated data should be saved | Feedback updated successfully | PASS |
| TC13 | Delete feedback | Selected record should be deleted | Record deleted successfully | PASS |
| TC14 | Restart application | Existing data should remain | Data persisted after restart | PASS |
| TC15 | Re-import same CSV | Existing rows should be detected as duplicates | Duplicate detection worked | PASS |
| TC16 | Open Follow-up page | Low-rating records should appear | Follow-up page opened | PASS |
| TC17 | Update follow-up status | Status should be updated | Status updated successfully | PASS |
| TC18 | Filter follow-up by status | Matching status records should appear | Status filter worked | PASS |
| TC19 | Export follow-up CSV | Follow-up CSV should download | CSV downloaded successfully | PASS |

## Testing Summary

- Total Test Cases: 19
- Passed: 19
- Failed: 0
- Pending: 0

**Note:** Results are recorded based on manual testing performed during project development.