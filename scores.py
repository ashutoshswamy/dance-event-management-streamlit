import pandas as pd
import streamlit as st


def _aggregate_averages(scores_collection):
    return list(
        scores_collection.aggregate(
            [
                {
                    "$group": {
                        "_id": {"participant_name": "$participant_name", "category": "$category"},
                        "average_score": {"$avg": "$score"},
                        "total_entries": {"$sum": 1},
                    }
                },
                {
                    "$project": {
                        "_id": 0,
                        "participant_name": "$_id.participant_name",
                        "category": "$_id.category",
                        "average_score": {"$round": ["$average_score", 2]},
                        "total_entries": 1,
                    }
                },
            ]
        )
    )


def recompute_results(scores_collection, results_collection):
    averages = _aggregate_averages(scores_collection)
    results_collection.delete_many({})
    if averages:
        results_collection.insert_many(averages)
    return averages


def render_scores_page(collections):
    st.title("Scores")
    scores = collections["scores"]
    results = collections["results"]

    c1, c2 = st.columns(2)
    c1.metric("Total Scores", scores.count_documents({}))
    c2.metric("Computed Results Rows", results.count_documents({}))

    participants = [r["name"] for r in collections["participants"].find({}, {"name": 1}).sort("name", 1)]
    judges = [r["judge_name"] for r in collections["judges"].find({}, {"judge_name": 1}).sort("judge_name", 1)]

    with st.form("score_form"):
        st.subheader("Score Entry")
        participant_name = st.selectbox("Participant Name", participants) if participants else st.text_input("Participant Name")
        judge_name = st.selectbox("Judge Name", judges) if judges else st.text_input("Judge Name")
        round_name = st.text_input("Round (e.g. Round1, Final)")
        category = st.selectbox("Category", ["solo", "duo", "group"])
        score = st.number_input("Score", min_value=0.0, max_value=10.0, step=0.1)

        c1, c2, c3 = st.columns(3)
        add_clicked = c1.form_submit_button("Add Score", type="primary")
        update_clicked = c2.form_submit_button("Update Score")
        delete_clicked = c3.form_submit_button("Delete Score")

    if add_clicked or update_clicked or delete_clicked:
        participant_name = (participant_name or "").strip()
        judge_name = (judge_name or "").strip()
        round_name = (round_name or "").strip()
        if not participant_name or not judge_name or not round_name:
            st.error("Participant Name, Judge Name, and Round are required.")
        else:
            try:
                filter_doc = {"participant_name": participant_name, "judge_name": judge_name, "round": round_name}
                if add_clicked:
                    scores.insert_one(
                        {
                            **filter_doc,
                            "category": category,
                            "score": float(score),
                        }
                    )
                    st.success("Score added.")
                elif update_clicked:
                    res = scores.update_one(filter_doc, {"$set": {"category": category, "score": float(score)}})
                    st.success("Score updated." if res.matched_count else "No matching score found.")
                else:
                    res = scores.delete_one(filter_doc)
                    st.success("Score deleted." if res.deleted_count else "No matching score found.")

                averages = recompute_results(scores, results)
                if averages:
                    st.info("Averages recomputed and stored in results collection.")
            except Exception as exc:
                st.error(f"Operation failed: {exc}")

    st.divider()
    st.subheader("Scores Table")
    rows = list(scores.find({}, {"_id": 0}).sort("_id", -1).limit(500))
    if rows:
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.info("No scores found.")

    st.subheader("Average Participant Score")
    avg_rows = list(results.find({}, {"_id": 0}).sort([("category", 1), ("average_score", -1), ("participant_name", 1)]))
    if avg_rows:
        st.dataframe(pd.DataFrame(avg_rows), use_container_width=True, hide_index=True)
