# Absenzen-Report-Tool
Analyses absences and generates reports per student.

## Usage
- `python -m venv venv`
- `source venv/bin/activate`
- `pip install -r requirements.txt`
- `cp .env.example .env` and fill in your own values
- Close the target classbook
- `python src/generate_report.py`

Recommended shell alias:
```sh
alias update-absences="source /path/to/absenzen-report/venv/bin/activate && python /path/to/absenzen-report/src/generate_report.py
```