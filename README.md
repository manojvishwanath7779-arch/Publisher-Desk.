# Publisher Desk

Publisher Desk is a Tkinter desktop application for managing a book publishing
house. It uses SQLite for application data and includes author and book
management, manuscript status tracking, royalties, reports, CSV export,
database backup and restore, and dashboard analytics.

## Install and run

Use Python 3.13 or a compatible Python version. Install dependencies in the
project virtual environment, then launch the app:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

The application database is stored at `database\publishing.db`. Do not delete
or recreate this file to reset the application; use the in-app backup and
restore page when intentionally replacing database contents.

## Visual design

The application uses a shared Warm Editorial theme across login, dashboard,
management, reporting, backup, activity-log, and password screens. The design
system is centralized in `gui/theme.py` with deep forest, warm ivory, antique
gold, sage, and muted mustard accents. It styles forms, action states, rounded
panels, selection tables, and dashboard charts. The login book illustration
is drawn with Tkinter Canvas, so it does not add an image dependency.

## Dashboard charts

The four dashboard charts use Matplotlib embedded with Tkinter's
`FigureCanvasTkAgg` and read their values from the live SQLite database.
Use **Refresh Analytics** after changing records to refresh the cards and
charts.

To visually verify each chart, open **Dashboard** in the application and
confirm:

- **Book Genre Distribution** changes after adding or editing books in
  different genres.
- **Manuscript Status Overview** changes after changing manuscript statuses.
- **Royalty Payment Status** changes after generating royalties or changing a
  payment status.
- **Printed Copies vs Sold Copies** changes after updating copy counts or
  recording royalty sales.

Resize the application window and verify that the chart panels resize with
the dashboard. With no books or royalties, the relevant charts should show an
empty-data message instead of raising an error.

## Activity history

Successful administrator actions are recorded in the activity log. Failed
operations are not logged, and an activity-log write failure does not undo a
successful application operation. The activity page can filter all known
actions and any additional action types present in the database.

## Run tests

```powershell
python -m unittest discover -s tests -v
```

## Final audit checklist

- [x] Author create, update, delete, duplicate, and linked-record behavior
- [x] Book create, update, delete, search, and activity logging
- [x] Manuscript status updates, validation, search, and activity logging
- [x] Royalty calculations at multiple rates/copy counts, inventory limits,
  payment updates, and reporting totals
- [x] Report queries and CSV export
- [x] Backup/restore round trip against a disposable test database
- [x] Login/logout handlers and password-change service behavior against a
  disposable test database
- [x] Dashboard metric aggregation and chart rendering logic
- [x] Project compilation and automated tests (14 tests)
- [x] Existing `database\publishing.db` integrity and record counts checked;
  no records were intentionally changed
- [ ] Full interactive startup-to-logout and GUI navigation check
