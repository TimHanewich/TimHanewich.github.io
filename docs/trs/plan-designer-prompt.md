## CONTEXT
I lead the Teacher Retirement System of Texas (TRS) effort to track and review legislative bills.

Create **ONLY the Dataverse tables and ONE Power Apps Model-Driven App** specified below. Preserve exact names, spellings, and requirements; add nothing beyond this scope. Do **NOT** create Canvas Apps, Copilot Studio agents, workflows, Power Automate flows, research automation, or Outlook email notifications.

## DATA LAYER
Create these Dataverse tables and columns:
- `Bill`: a tracked bill
    - `Bill Number` (Text): bill number, e.g. HB-320
    - `Bill Title` (Text): official short title
    - `Bill Content` (Text, Multiple Lines): the content of the Bill itself
    - `From Session` (Text): legislative session
    - `Bill Status` (Choice): tracking status. Choice options are `Search`, `Legal Review`, and `Tracking`
    - `Assigned Analyst` (Text): assigned staff member name
    - `Source` (URL): direct bill link
- `Bill Research Run`: an individual research run
    - `Bill` (lookup to `Bill`): parent bill
    - `Result` (Text, multi-line): research result
    - `Completed on` (Date & Time): completion timestamp
    - `Research Actions` (Text, multi-line): actions taken
- `Bill Legal Review`: an individual legal review
    - `Bill Legal Review Name`: general name of the request with high level details. The Primary Column of the table.
    - `Bill` (lookup to `Bill`): parent bill
    - `Commentary` (Text, multi-line): legal staff comments
    - `Status` (Choice): review status. Choices optins are `Review Pending` and `Review Complete`

Relationships: each bill can have multiple research runs and legal reviews; each run/review belongs to one bill. Each bill can have one assigned analyst; each user can be assigned multiple bills.

## BILL TRACKING APP
- Create **ONE Power Apps Model-Driven App**, named `TRS Bill Tracking`, for a small group of Bill Tracking Specialists and Legal Staff.
- Use the tables above, with navigation to `Bill`, `Bill Research Run`, and `Bill Legal Review`.
- Specialists must be able to create, save, open, and update bills, entering bill number, title, session, status, assigned analyst, and source.
- Each bill's main form must include related-record subgrids for `Bill Research Run` and `Bill Legal Review`, filtered to that bill.
- Staff must be able to review research results, completion dates, and actions through standard research-run forms and views. Do not automate research or research-run creation.
- Legal Staff must be able to open bills, review details and related research runs, and create linked legal reviews. They must enter commentary, select status and outcome, save, and reopen/update reviews.
- Include standard main forms and list views for all three custom tables. The bill list must show `Bill Number`, `Bill Title`, `From Session`, `Status`, and `Assigned Analyst`, with standard searching, sorting, and filtering.
- Keep everything within this app; create no additional apps or broader-architecture agent, workflow, research, or notification components.
