"""Event CRUD module."""


def add_event(collection, event_data):
    return collection.insert_one(event_data).inserted_id


def update_event(collection, event_name, update_data):
    return collection.update_one({"event_name": event_name}, {"$set": update_data}).modified_count


def delete_event(collection, event_name):
    return collection.delete_one({"event_name": event_name}).deleted_count


def view_events(collection, search_filter=None):
    if search_filter is None:
        search_filter = {}
    return list(collection.find(search_filter, {"_id": 0}))
