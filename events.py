import pandas as pd
import streamlit as st


def render_events_page(collections):
    st.title("Events")
    events = collections["events"]

    st.metric("Total Events", events.count_documents({}))

    with st.form("event_form"):
        st.subheader("Event Form")
        event_name = st.text_input("Event Name")
        date = st.date_input("Date")
        venue = st.text_input("Venue")
        category = st.selectbox("Category", ["solo", "duo", "group"])
        time_slot = st.text_input("Time Slot (e.g. 10:00-12:00)")

        c1, c2, c3 = st.columns(3)
        add_clicked = c1.form_submit_button("Add Event", type="primary")
        update_clicked = c2.form_submit_button("Update Event")
        delete_clicked = c3.form_submit_button("Delete Event")

    if add_clicked or update_clicked or delete_clicked:
        event_name = event_name.strip()
        if not event_name:
            st.error("Event Name is required.")
        else:
            try:
                doc = {
                    "event_name": event_name,
                    "date": str(date),
                    "venue": venue.strip(),
                    "category": category,
                    "time_slot": time_slot.strip(),
                }
                if add_clicked:
                    events.insert_one(doc)
                    st.success("Event added.")
                elif update_clicked:
                    res = events.update_one({"event_name": event_name}, {"$set": doc})
                    st.success("Event updated." if res.matched_count else "No event found with that name.")
                else:
                    res = events.delete_one({"event_name": event_name})
                    st.success("Event deleted." if res.deleted_count else "No event found with that name.")
            except Exception as exc:
                st.error(f"Operation failed: {exc}")

    st.divider()
    st.subheader("Event Schedule")
    rows = list(events.find({}, {"_id": 0}).sort("date", 1))
    if rows:
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.info("No events found.")
