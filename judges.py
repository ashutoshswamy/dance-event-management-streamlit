import pandas as pd
import streamlit as st


def add_judge(collection, judge_data):
    return collection.insert_one(judge_data).inserted_id


def update_judge(collection, judge_name, update_data):
    return collection.update_one({"judge_name": judge_name}, {"$set": update_data}).modified_count


def delete_judge(collection, judge_name):
    return collection.delete_one({"judge_name": judge_name}).deleted_count


def view_judges(collection, search_filter=None):
    if search_filter is None:
        search_filter = {}
    return list(collection.find(search_filter, {"_id": 0}))


def render_judges_page(collections):
    st.title("Judges")
    judges = collections["judges"]

    st.metric("Total Judges", judges.count_documents({}))

    with st.form("judge_form"):
        st.subheader("Judge Form")
        judge_name = st.text_input("Judge Name")
        experience = st.number_input("Experience (years)", min_value=0, max_value=80, step=1)
        assigned_category = st.selectbox("Assigned Category", ["solo", "duo", "group"])

        c1, c2, c3 = st.columns(3)
        add_clicked = c1.form_submit_button("Add Judge", type="primary")
        update_clicked = c2.form_submit_button("Update Judge")
        delete_clicked = c3.form_submit_button("Delete Judge")

    if add_clicked or update_clicked or delete_clicked:
        judge_name = judge_name.strip()
        if not judge_name:
            st.error("Judge Name is required.")
        else:
            try:
                doc = {
                    "judge_name": judge_name,
                    "experience": int(experience),
                    "assigned_category": assigned_category,
                }
                if add_clicked:
                    judges.insert_one(doc)
                    st.success("Judge added.")
                elif update_clicked:
                    res = judges.update_one({"judge_name": judge_name}, {"$set": doc})
                    st.success("Judge updated." if res.matched_count else "No judge found with that name.")
                else:
                    res = judges.delete_one({"judge_name": judge_name})
                    st.success("Judge deleted." if res.deleted_count else "No judge found with that name.")
            except Exception as exc:
                st.error(f"Operation failed: {exc}")

    st.divider()
    st.subheader("Judges List")
    rows = list(judges.find({}, {"_id": 0}).sort("judge_name", 1))
    if rows:
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.info("No judges found.")
