import pandas as pd
import streamlit as st


def _distinct(coll, field):
    try:
        values = coll.distinct(field)
    except Exception:
        values = []
    return sorted([v for v in values if v is not None])


def _averages_pipeline(match_stage, min_entries):
    pipeline = [
        {"$match": match_stage} if match_stage else {"$match": {}},
        {
            "$group": {
                "_id": {"participant_name": "$participant_name", "category": "$category"},
                "average_score": {"$avg": "$score"},
                "total_entries": {"$sum": 1},
            }
        },
        {"$match": {"total_entries": {"$gte": int(min_entries)}}},
        {
            "$project": {
                "_id": 0,
                "participant_name": "$_id.participant_name",
                "category": "$_id.category",
                "average_score": {"$round": ["$average_score", 2]},
                "total_entries": 1,
            }
        },
        {"$sort": {"category": 1, "average_score": -1, "participant_name": 1}},
    ]
    return pipeline


def _compute_averages(scores_collection, match_stage, min_entries):
    return list(scores_collection.aggregate(_averages_pipeline(match_stage, min_entries)))


def _compute_winners(scores_collection, match_stage, min_entries):
    pipeline = _averages_pipeline(match_stage, min_entries) + [
        {
            "$group": {
                "_id": "$category",
                "winner": {"$first": "$participant_name"},
                "top_score": {"$first": "$average_score"},
                "entries": {"$first": "$total_entries"},
            }
        },
        {"$project": {"_id": 0, "category": "$_id", "winner": 1, "top_score": 1, "entries": 1}},
        {"$sort": {"category": 1}},
    ]
    return list(scores_collection.aggregate(pipeline))


def render_leaderboard_page(collections):
    st.title("Leaderboard")
    st.write("Category-wise winners and ranking table computed via MongoDB aggregation pipeline on `scores`.")

    scores = collections["scores"]
    results = collections["results"]

    c1, c2 = st.columns(2)
    c1.metric("Total Scores", scores.count_documents({}))
    c2.metric("Results Rows", results.count_documents({}))

    if scores.count_documents({}) == 0:
        st.warning("No scores found. Add score entries first.")
        return

    with st.expander("Filters and Options", expanded=True):
        col1, col2, col3, col4 = st.columns(4)
        category = col1.selectbox("Category", ["all", "solo", "duo", "group"], index=0)

        all_rounds = _distinct(scores, "round")
        rounds = col2.multiselect("Rounds", all_rounds, default=all_rounds)

        all_judges = _distinct(scores, "judge_name")
        judges = col3.multiselect("Judges", all_judges, default=all_judges)

        min_entries = col4.number_input("Min score entries", min_value=1, max_value=50, value=1, step=1)

        col5, col6 = st.columns(2)
        top_n = col5.slider("Top N rows", min_value=5, max_value=100, value=25, step=5)
        persist = col6.checkbox("Persist averages to `results`", value=False)

    match_stage = {}
    if category != "all":
        match_stage["category"] = category
    if rounds:
        match_stage["round"] = {"$in": rounds}
    if judges:
        match_stage["judge_name"] = {"$in": judges}

    st.subheader("Top Participants (Category-wise)")
    winners = _compute_winners(scores, match_stage, min_entries=min_entries)
    if not winners:
        st.info("No winners found for the selected filters.")
    else:
        st.dataframe(pd.DataFrame(winners), use_container_width=True, hide_index=True)

    st.subheader("Ranking Table")
    averages = _compute_averages(scores, match_stage, min_entries=min_entries)
    if not averages:
        st.info("No ranking data found for the selected filters.")
        return

    df = pd.DataFrame(averages)
    df = df.sort_values(["category", "average_score", "participant_name"], ascending=[True, False, True]).head(int(top_n))
    st.dataframe(df, use_container_width=True, hide_index=True)

    if persist:
        # Persist full (unlimited) computed averages for the current filters.
        try:
            results.delete_many({})
            results.insert_many(averages)
            st.success("Saved computed averages to `results`.")
        except Exception as exc:
            st.error(f"Failed to persist results: {exc}")
