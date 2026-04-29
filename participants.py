import pandas as pd
import streamlit as st


def _participants_table(collection):
    rows = list(collection.find({}, {"_id": 0}).sort("name", 1))
    if not rows:
        st.info("No participants found.")
        return
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


def render_participants_page(collections):
    st.title("Participants")
    participants = collections["participants"]

    st.metric("Total Participants", participants.count_documents({}))

    with st.form("participant_form"):
        st.subheader("Participant Form")
        name = st.text_input("Name")
        age = st.number_input("Age", min_value=1, max_value=120, step=1)
        city = st.text_input("City")
        team_name = st.text_input("Team Name")
        category = st.selectbox("Category", ["solo", "duo", "group"])

        c1, c2, c3 = st.columns(3)
        add_clicked = c1.form_submit_button("Add Participant", type="primary")
        update_clicked = c2.form_submit_button("Update Participant")
        delete_clicked = c3.form_submit_button("Delete Participant")

    if add_clicked or update_clicked or delete_clicked:
        name = name.strip()
        if not name:
            st.error("Name is required.")
        else:
            try:
                if add_clicked:
                    doc = {
                        "name": name,
                        "age": int(age),
                        "city": city.strip(),
                        "team_name": team_name.strip(),
                        "category": category,
                    }
                    participants.insert_one(doc)
                    st.success("Participant added.")
                elif update_clicked:
                    update = {
                        "age": int(age),
                        "city": city.strip(),
                        "team_name": team_name.strip(),
                        "category": category,
                    }
                    res = participants.update_one({"name": name}, {"$set": update})
                    if res.matched_count == 0:
                        st.warning("No participant found with that name.")
                    else:
                        st.success("Participant updated.")
                else:
                    res = participants.delete_one({"name": name})
                    if res.deleted_count == 0:
                        st.warning("No participant found with that name.")
                    else:
                        st.success("Participant deleted.")
            except Exception as exc:  # streamlit UI layer; show message
                st.error(f"Operation failed: {exc}")

    st.divider()
    st.subheader("Participants Table")
    _participants_table(participants)
