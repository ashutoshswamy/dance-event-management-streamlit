"""Analytics (Pandas + Plotly) for Streamlit UI."""

import pandas as pd
import plotly.express as px
import streamlit as st


def _df(records):
    if not records:
        return pd.DataFrame()
    return pd.DataFrame(records)


def _multiselect_all(label, options, default_all=True, key=None):
    options = [o for o in options if pd.notna(o)]
    options = sorted(set(options))
    default = options if default_all else []
    return st.multiselect(label, options, default=default, key=key)


def _apply_filters(p_df, s_df, categories, cities, judges, rounds):
    if not p_df.empty:
        if categories and "category" in p_df.columns:
            p_df = p_df[p_df["category"].isin(categories)]
        if cities and "city" in p_df.columns:
            p_df = p_df[p_df["city"].isin(cities)]

    if not s_df.empty:
        if categories and "category" in s_df.columns:
            s_df = s_df[s_df["category"].isin(categories)]
        if judges and "judge_name" in s_df.columns:
            s_df = s_df[s_df["judge_name"].isin(judges)]
        if rounds and "round" in s_df.columns:
            s_df = s_df[s_df["round"].isin(rounds)]

    return p_df, s_df


def render_analytics_page(collections):
    st.title("Analytics")
    st.caption("Use filters and options to customize charts and tables.")

    participants_records = list(collections["participants"].find({}, {"_id": 0}))
    scores_records = list(collections["scores"].find({}, {"_id": 0}))
    results_records = list(collections["results"].find({}, {"_id": 0}))

    p_df = _df(participants_records)
    s_df = _df(scores_records)
    r_df = _df(results_records)

    with st.expander("Filters and Options", expanded=True):
        c1, c2, c3, c4 = st.columns(4)

        categories = _multiselect_all(
            "Category",
            (p_df["category"].tolist() if "category" in p_df.columns else [])
            + (s_df["category"].tolist() if "category" in s_df.columns else []),
            key="an_cat",
        )
        cities = _multiselect_all(
            "City",
            (p_df["city"].tolist() if "city" in p_df.columns else []),
            key="an_city",
        )
        judges = _multiselect_all(
            "Judge",
            (s_df["judge_name"].tolist() if "judge_name" in s_df.columns else []),
            key="an_judge",
        )
        rounds = _multiselect_all(
            "Round",
            (s_df["round"].tolist() if "round" in s_df.columns else []),
            key="an_round",
        )

        agg_method = c1.selectbox("Score aggregation", ["mean", "median"], index=0)
        top_n = c2.slider("Top N participants", min_value=5, max_value=50, value=15, step=5)
        show_tables = c3.checkbox("Show tables", value=True)
        sort_order = c4.selectbox("Sort order", ["descending", "ascending"], index=0)

    p_df, s_df = _apply_filters(p_df, s_df, categories, cities, judges, rounds)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Participants (filtered)", int(len(p_df)))
    m2.metric("Scores (filtered)", int(len(s_df)))
    m3.metric("Judges (filtered)", int(s_df["judge_name"].nunique()) if "judge_name" in s_df.columns else 0)
    m4.metric("Rounds (filtered)", int(s_df["round"].nunique()) if "round" in s_df.columns else 0)

    st.divider()

    st.subheader("Participant vs Average Score")
    if s_df.empty or "participant_name" not in s_df.columns or "score" not in s_df.columns:
        st.info("No score data available.")
    else:
        g = s_df.groupby("participant_name")["score"]
        if agg_method == "median":
            ps_df = g.median().reset_index(name="score")
        else:
            ps_df = g.mean().reset_index(name="score")

        ascending = sort_order == "ascending"
        ps_df = ps_df.sort_values("score", ascending=ascending).head(top_n)

        fig = px.bar(
            ps_df,
            x="participant_name",
            y="score",
            title=f"Participant vs {agg_method.title()} Score (Top {len(ps_df)})",
        )
        fig.update_layout(xaxis_title="Participant", yaxis_title=f"{agg_method.title()} score")
        st.plotly_chart(fig, use_container_width=True)

        if show_tables:
            st.dataframe(ps_df, use_container_width=True, hide_index=True)
            st.download_button(
                "Download participant scores CSV",
                data=ps_df.to_csv(index=False).encode("utf-8"),
                file_name="participant_scores.csv",
                mime="text/csv",
            )

    st.subheader("Category-wise Participation Distribution")
    if p_df.empty or "category" not in p_df.columns:
        st.info("No participant data available.")
    else:
        cat_counts = p_df["category"].value_counts().reset_index()
        cat_counts.columns = ["category", "count"]
        fig = px.pie(cat_counts, names="category", values="count", title="Category-wise Participation")
        st.plotly_chart(fig, use_container_width=True)
        if show_tables:
            st.dataframe(cat_counts, use_container_width=True, hide_index=True)

    st.subheader("City-wise Participation")
    if p_df.empty or "city" not in p_df.columns:
        st.info("No participant data available.")
    else:
        city_counts = p_df["city"].value_counts().reset_index()
        city_counts.columns = ["city", "count"]
        fig = px.bar(city_counts, x="city", y="count", title="City-wise Participation")
        st.plotly_chart(fig, use_container_width=True)
        if show_tables:
            st.dataframe(city_counts, use_container_width=True, hide_index=True)

    st.subheader("Judge Scoring Trends by Round")
    if s_df.empty or "round" not in s_df.columns or "judge_name" not in s_df.columns or "score" not in s_df.columns:
        st.info("No score data with round/judge available.")
    else:
        g = s_df.groupby(["round", "judge_name"])["score"]
        if agg_method == "median":
            trend_df = g.median().reset_index(name="score")
        else:
            trend_df = g.mean().reset_index(name="score")

        fig = px.line(
            trend_df,
            x="round",
            y="score",
            color="judge_name",
            markers=True,
            title=f"Judge Scoring Trends ({agg_method.title()})",
        )
        st.plotly_chart(fig, use_container_width=True)
        if show_tables:
            st.dataframe(trend_df, use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("Computed Results Snapshot")
    if r_df.empty:
        st.info("No computed results found in `results` collection. Add scores to compute averages.")
    else:
        if categories and "category" in r_df.columns:
            r_df = r_df[r_df["category"].isin(categories)]
        st.dataframe(r_df.sort_values(["category", "average_score"], ascending=[True, False]), use_container_width=True, hide_index=True)


# Backward-compatible wrappers (kept so older imports don't break).
# These do not depend on Streamlit session state.


def participant_vs_score_chart(scores_records):
    df = _df(scores_records)
    if df.empty:
        print("No score data available for participant vs score chart.")
        return
    avg_df = df.groupby("participant_name", as_index=False)["score"].mean().sort_values("score", ascending=False)
    px.bar(avg_df, x="participant_name", y="score", title="Participant vs Average Score").show()


def category_participation_pie(participants_records):
    df = _df(participants_records)
    if df.empty or "category" not in df.columns:
        print("No participant data available for category distribution chart.")
        return
    cat_counts = df["category"].value_counts().reset_index()
    cat_counts.columns = ["category", "count"]
    px.pie(cat_counts, names="category", values="count", title="Category-wise Participation Distribution").show()


def city_wise_participation_chart(participants_records):
    df = _df(participants_records)
    if df.empty or "city" not in df.columns:
        print("No participant data available for city-wise chart.")
        return
    city_counts = df["city"].value_counts().reset_index()
    city_counts.columns = ["city", "count"]
    px.bar(city_counts, x="city", y="count", title="City-wise Participation").show()


def judge_scoring_trends(scores_records):
    df = _df(scores_records)
    if df.empty or "round" not in df.columns:
        print("No score data available for judge trends chart.")
        return
    trend_df = df.groupby(["round", "judge_name"], as_index=False)["score"].mean()
    px.line(trend_df, x="round", y="score", color="judge_name", markers=True, title="Judge Scoring Trends by Round").show()

