# LunchLab AI Growth Automation

Which offices are worth researching for a lunch delivery pilot, and what would a team lunch cost their employer?

LunchLab explores both questions. A **local Launch Desk** ranks potential customers, explains what still needs checking, and prepares outreach for review. A **public budget planner** lets an office manager estimate a monthly lunch subsidy and submit a fictional tasting request.

**[Try the live budget planner](https://lunchlab-dev.streamlit.app/)** · Hosted on Streamlit Community Cloud · German interface

I built this independent prototype for a Bella&Bona application. The portfolio examples use fictional companies. No sales messages, invitations, or ads are sent.

## Try it in your browser

1. Open [LunchLab](https://lunchlab-dev.streamlit.app/) and keep Nürnberg selected.
2. Start with 120 employees, 75% attendance and 40% participation. That gives 36 lunches per day.
3. Change **Zuschuss je Essen** from €3 to €4. At 20 delivery days per month, the employer budget rises from **€2,160 to €2,880**.
4. To explore the simulated CRM, expand **Probiertermin anfragen**. Use invented details and an address such as `alex@example.com`.

The calculator works without contact details. Saving a test inquiry creates an internal follow-up task. The full research and rehearsal tools run locally.

## The problem

A company with a large workforce might have a small local office, an existing canteen, or few employees on site. A company directory alone cannot answer those questions. LunchLab shows which evidence influenced each ranking and what a person should verify next.

## Features

- **Research** two saved markets or optionally discover additional organizations through Wikidata. Filter by missing headcount, canteen risk or shortlist status and export the visible rows.
- **Test a ranking** by adding temporary evidence. A canteen mention sends the example below to review even when the company has a strong score.
- **Review German outreach** across email and LinkedIn. Each shortlisted account in the top ten gets six drafts with suggested timing.
- **Practice an English call** by typing or speaking. The simulator handles pricing questions, canteen objections and opt-outs. A mock reservation requires confirmation.
- **Generate campaign assets** from ten briefs. Each concept has a square image, a three-page PDF and a short video.
- **Estimate lunch costs** and record a simulated inquiry with a suggested next action.

## Screenshots

### Budget planner

The default scenario shows the employer contribution alongside the employee share and total meal value.

![German lunch budget calculator showing a monthly subsidy of €2,160](screenshots/calculator.png)

### Market research

The fictional Nürnberg market has 53 shortlisted accounts. None are marked qualified.

![Launch Desk with the Nürnberg research funnel and a fictional company](screenshots/research.png)

### Draft Studio

The reviewer can inspect the message and the timing before rehearsing a call.

![German email draft and LinkedIn sequence for Lichtbogen Demo NUE09](screenshots/drafts.png)

### Campaign examples

| Office management | Finance | HR |
|---|---|---|
| ![Coordinating team orders](launch-desk/creatives/01-Admin.png) | ![Calculating the cost of a subsidy](launch-desk/creatives/02-Subsidy.png) | ![Individual lunch choices](launch-desk/creatives/03-Choice.png) |

[View the finance carousel](launch-desk/creatives/02-Subsidy.pdf) · [Open the video file](launch-desk/creatives/02-Subsidy.mp4) · [Browse all assets](launch-desk/creatives)

## How it works

```mermaid
flowchart TD
    A[Saved examples or optional Wikidata search] --> B[Deduplicate and screen sites]
    B --> C[Score signals and list open questions]
    C --> D[Human review of top ten accounts]
    D --> E[Drafts and call rehearsal]
    F[Campaign briefs] --> G[PNG, PDF and MP4]
    H[Public budget planner] --> I[Optional fictional inquiry]
    I --> J[CRM record and follow-up task]
```

These workflows can run independently. Rehearsal results stay separate from the calculator's inquiry database.

## Product decisions

| Decision | Why it matters |
|---|---|
| Keep qualification separate from ranking | A high score cannot establish who makes the decision or whether the office needs an alternative. |
| Show the calculation before the form | Visitors can compare subsidies without giving contact details. |
| Require review before a rehearsal | A draft is a suggestion. The simulation has no delivery or calendar integration. |
| Use a small intent classifier and explicit response rules | A reviewer can inspect why a phrase triggers an offer, a refusal or a mock booking. |

## Technology

| Area | Implementation |
|---|---|
| Public application | Python, Streamlit, SQLite or optional PostgreSQL |
| Local workspace | Python HTTP server, HTML, CSS and JavaScript |
| Research | JSON, CSV, regular expressions and optional Wikidata queries |
| Call rehearsal | Word-frequency intent scoring, rule-based safeguards and browser speech APIs |
| Creative generation | Pillow, Lato fonts and FFmpeg |

## Project structure

| Path | Purpose |
|---|---|
| [inbound](inbound/) | Hosted calculator and simulated CRM |
| [launch-desk](launch-desk/) | Local dashboard, research pipeline, creative engine and rehearsal |
| [screenshots](screenshots/) | Local product walkthrough using sample data |
| [tests](tests/) | Offline portfolio regression tests |
| [docs](docs/) | Scoring example, test procedure and experiment design |

## Local setup

Use Python 3.12. Run the following commands from the repository root in Windows CMD. On macOS or Linux, use `python3` in place of `py`.

### Start the Launch Desk

```sh
py launch-desk/app.py
```

Open [localhost on port 8765](http://127.0.0.1:8765). Keep **Include live discovery** unchecked and select Nürnberg or Hamburg to work with saved examples. Stop any previous Launch Desk instance using that port first.

### Start the budget planner

In a second terminal, preferably in a virtual environment, run

```sh
py -m pip install -r inbound/requirements.txt
py -m streamlit run inbound/streamlit_app.py
```

### Generate one creative concept

```sh
py -m pip install -r launch-desk/requirements-creative.txt
py launch-desk/creative.py Hamburg 2
```

The preview goes into `launch-desk/preview/`. Omitting the number regenerates the full creative set and replaces the corresponding assets and manifest.

## Public demo and privacy

Use invented details only. The public form accepts addresses under `example.com`. It stores test submissions on the server and displays the latest request for the current session. Clearing the view leaves the stored row intact. The app removes entries older than seven days on a subsequent write. Local SQLite storage on the hosted service may reset earlier.

Optional live discovery can return real organizations. Browser dictation may send speech to a browser provider. Use the typed rehearsal for an offline example. The portfolio contains no evidence of customer adoption, conversion rates or booked meetings.

## Validation and performance

Five offline checks passed on a local portfolio copy with the fictional fixture. The results describe sample data and software behavior. No sales performance or load benchmark has been measured.

| Saved market | Records | Shortlist | Review | Drafts |
|---|---:|---:|---:|---:|
| Nürnberg | 96 | 53 | 43 | 60 |
| Hamburg | 24 | 14 | 10 | 60 |

Run the portfolio suite from the repository root.

```sh
py -m unittest discover -s tests -v
```

The original checks inside `launch-desk/` assume the earlier research dataset. Use the suite above for the fictional portfolio.

## Planned improvements

- Compare research time and shortlist quality against a manual review of the same sample.
- Measure how often the call simulator misclassifies ambiguous replies.
- Evaluate which budget scenarios visitors find most useful before adding more form fields.

## Additional documentation

- [Ranking walkthrough and test plan](docs/portfolio.md)
- [Calculator setup and storage](inbound/README.md)
- [Creative briefs](launch-desk/briefs.csv)

## Author

**Dev Harshul Savaliya** · AI Product Management

[GitHub](https://github.com/DevSavaliya) · [LinkedIn](https://www.linkedin.com/in/dev-savaliya/)

## License

The included Lato fonts are distributed under the [SIL Open Font License](launch-desk/fonts/OFL.txt). No separate open-source license has been selected for the project code.
