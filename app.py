import json
from pathlib import Path

import pandas as pd
import streamlit as st

from analytics import render_analytics_page
from db_connection import get_collections, get_database
from events import render_events_page
from judges import render_judges_page
from participants import render_participants_page
from scores import render_scores_page
from teams import render_teams_page
from leaderboard import render_leaderboard_page


def _load_sample_data(collections):
    sample_path = Path(__file__).parent / "sample_data.json"
    if not sample_path.exists():
        st.error("sample_data.json not found.")
        return

    with open(sample_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    for key, docs in data.items():
        if key not in collections:
            continue
        collections[key].delete_many({})
        if docs:
            collections[key].insert_many(docs)

    st.success("Sample data loaded into MongoDB.")


def _delete_all_data(collections):
    # No reliable way to tag “sample” vs “real” docs, so this clears all collections.
    for name, coll in collections.items():
        coll.delete_many({})
    st.success("All data deleted from MongoDB collections.")


def _dashboard_cards(collections):
    participants_count = collections["participants"].count_documents({})
    teams_count = collections["teams"].count_documents({})
    events_count = collections["events"].count_documents({})

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Participants", participants_count)
    c2.metric("Total Teams", teams_count)
    c3.metric("Total Events", events_count)

    st.subheader("Recent Entries")
    p = list(collections["participants"].find({}, {"_id": 0}).sort("_id", -1).limit(5))
    e = list(collections["events"].find({}, {"_id": 0}).sort("_id", -1).limit(5))
    s = list(collections["scores"].find({}, {"_id": 0}).sort("_id", -1).limit(5))

    col_a, col_b, col_c = st.columns(3)
    col_a.caption("Participants (latest 5)")
    col_a.dataframe(pd.DataFrame(p), use_container_width=True, hide_index=True)
    col_b.caption("Events (latest 5)")
    col_b.dataframe(pd.DataFrame(e), use_container_width=True, hide_index=True)
    col_c.caption("Scores (latest 5)")
    col_c.dataframe(pd.DataFrame(s), use_container_width=True, hide_index=True)


def render_dashboard_page(collections):
    st.title("Dance Event Management System")
    st.write("MongoDB Atlas backed Streamlit dashboard for events, teams, participants, judges, scoring, analytics, and leaderboard.")

    _dashboard_cards(collections)

    st.divider()
    st.subheader("Quick Actions")
    if st.button("Load Sample Dataset", type="primary"):
        _load_sample_data(collections)
        st.rerun()

    with st.expander("Delete Sample Dataset", expanded=False):
        st.write("This clears all collections (participants, teams, events, judges, scores, results).")
        confirm = st.checkbox("I understand this will delete all data.")
        if st.button("Delete All Data", type="secondary", disabled=not confirm):
            _delete_all_data(collections)
            st.rerun()


def main():
    st.set_page_config(page_title="Dance Event Management", layout="wide")

    @st.cache_resource
    def _cached_db():
        return get_database()

    try:
        db = _cached_db()
    except RuntimeError as exc:
        st.error(str(exc))
        st.stop()

    collections = get_collections(db)

    st.sidebar.title("Navigation")
    st.sidebar.subheader("Admin")
    if st.sidebar.button("Load Sample Dataset"):
        _load_sample_data(collections)
        st.rerun()
    confirm_del = st.sidebar.checkbox("Confirm delete all data")
    if st.sidebar.button("Delete All Data", disabled=not confirm_del):
        _delete_all_data(collections)
        st.rerun()

    st.sidebar.divider()
    page = st.sidebar.radio(
        "Go to",
        [
            "Dashboard",
            "Participants",
            "Teams",
            "Events",
            "Judges",
            "Scores",
            "Analytics",
            "Leaderboard",
        ],
    )

    if page == "Dashboard":
        render_dashboard_page(collections)
    elif page == "Participants":
        render_participants_page(collections)
    elif page == "Teams":
        render_teams_page(collections)
    elif page == "Events":
        render_events_page(collections)
    elif page == "Judges":
        render_judges_page(collections)
    elif page == "Scores":
        render_scores_page(collections)
    elif page == "Analytics":
        render_analytics_page(collections)
    elif page == "Leaderboard":
        render_leaderboard_page(collections)


if __name__ == "__main__":
    main()
