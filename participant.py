"""Participant CRUD module."""


def add_participant(collection, participant_data):
    """Insert a new participant."""
    return collection.insert_one(participant_data).inserted_id


def update_participant(collection, participant_name, update_data):
    """Update participant details by participant name."""
    return collection.update_one({"name": participant_name}, {"$set": update_data}).modified_count


def delete_participant(collection, participant_name):
    """Delete participant by name."""
    return collection.delete_one({"name": participant_name}).deleted_count


def view_participants(collection, search_filter=None):
    """View participants with optional filter."""
    if search_filter is None:
        search_filter = {}
    return list(collection.find(search_filter, {"_id": 0}))


def print_participants(participants):
    """Pretty print participant records."""
    if not participants:
        print("No participants found.")
        return
    for row in participants:
        print(row)
