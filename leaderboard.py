import pandas as pd
import streamlit as st


def _winners_category_wise(results_collection):
    pipeline = [
        {"$sort": {"category": 1, "average_score": -1}},
        {
            "$group": {
                "_id": "$category",
                "winner": {"$first": "$participant_name"},
                "top_score": {"$first": "$average_score"},
            }
        },
        {"$project": {"_id": 0, "category": "$_id", "winner": 1, "top_score": 1}},
    ]
    return list(results_collection.aggregate(pipeline))


def _ranking_table(results_collection, category=None):
    q = {}
    if category and category != "all":
        q["category"] = category
    rows = list(results_collection.find(q, {"_id": 0}).sort([("average_score", -1), ("participant_name", 1)]))
    return rows


def render_leaderboard_page(collections):
    st.title("Leaderboard")
    st.write("Category-wise winners and rankings computed via MongoDB aggregation pipeline.")

    results = collections["results"]
    if results.count_documents({}) == 0:
        st.warning("No computed results yet. Go to Scores page and add a score to compute averages.")
        return

    st.subheader("Top Participants (Category-wise)")
    winners = _winners_category_wise(results)
    if winners:
        st.dataframe(pd.DataFrame(winners), use_container_width=True, hide_index=True)

    st.subheader("Ranking Table")
    category = st.selectbox("Filter by category", ["all", "solo", "duo", "group"])
    ranking = _ranking_table(results, category=category)
    if ranking:
        st.dataframe(pd.DataFrame(ranking), use_container_width=True, hide_index=True)
    else:
        st.info("No ranking data found.")
