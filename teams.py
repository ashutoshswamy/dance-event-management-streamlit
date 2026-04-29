import pandas as pd
import streamlit as st


def render_teams_page(collections):
    st.title("Teams")
    teams = collections["teams"]

    st.metric("Total Teams", teams.count_documents({}))

    with st.form("team_form"):
        st.subheader("Team Form")
        team_name = st.text_input("Team Name")
        members_count = st.number_input("Members Count", min_value=1, max_value=500, step=1)
        coach_name = st.text_input("Coach Name")
        category = st.selectbox("Category", ["solo", "duo", "group"])

        c1, c2, c3 = st.columns(3)
        add_clicked = c1.form_submit_button("Add Team", type="primary")
        update_clicked = c2.form_submit_button("Update Team")
        delete_clicked = c3.form_submit_button("Delete Team")

    if add_clicked or update_clicked or delete_clicked:
        team_name = team_name.strip()
        if not team_name:
            st.error("Team Name is required.")
        else:
            try:
                if add_clicked:
                    teams.insert_one(
                        {
                            "team_name": team_name,
                            "members_count": int(members_count),
                            "coach_name": coach_name.strip(),
                            "category": category,
                        }
                    )
                    st.success("Team added.")
                elif update_clicked:
                    res = teams.update_one(
                        {"team_name": team_name},
                        {
                            "$set": {
                                "members_count": int(members_count),
                                "coach_name": coach_name.strip(),
                                "category": category,
                            }
                        },
                    )
                    st.success("Team updated." if res.matched_count else "No team found with that name.")
                else:
                    res = teams.delete_one({"team_name": team_name})
                    st.success("Team deleted." if res.deleted_count else "No team found with that name.")
            except Exception as exc:
                st.error(f"Operation failed: {exc}")

    st.divider()
    st.subheader("Teams List")
    rows = list(teams.find({}, {"_id": 0}).sort("team_name", 1))
    if rows:
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.info("No teams found.")
