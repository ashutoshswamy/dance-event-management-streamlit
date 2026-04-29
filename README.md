# Dance Event Management System

Streamlit + MongoDB Atlas based web application for managing dance participants, teams, events, judges, scoring, results, analytics, and leaderboard.

## Stack
- Python
- MongoDB Atlas (`pymongo`)
- Pandas
- Streamlit
- Plotly

## Project Structure

```text
project/
├── app.py
├── db_connection.py
├── participants.py
├── teams.py
├── events.py
├── judges.py
├── scores.py
├── analytics.py
├── leaderboard.py
├── sample_data.json
└── requirements.txt
```

## Database
- Connection URI is configured in `db_connection.py`
- Database name: `dance_event_management`
- Collections auto-created:
  - `participants`
  - `teams`
  - `events`
  - `judges`
  - `scores`
  - `results`

## Indexing Example
Indexes are created in `db_connection.py`:
- `participants.name`
- `scores.participant_name`

## Aggregation Pipeline Example
Winner computation is implemented in `scoring.py` using aggregation:
- `calculate_average_score()` groups participant scores and computes average
- `determine_winners()` identifies top performer category-wise

## Setup

```bash
cd project
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
```

## Run

```bash
cd project
streamlit run app.py
```

From the Dashboard page, click **Load Sample Dataset** to load `sample_data.json`.

## Analytics
Analytics page generates interactive Plotly charts:
1. Bar: participant vs average score
2. Pie: category-wise participation distribution
3. Bar: city-wise participation
4. Line: judge scoring trends by round
