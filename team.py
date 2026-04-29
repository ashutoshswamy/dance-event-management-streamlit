"""Team CRUD module."""


def add_team(collection, team_data):
    return collection.insert_one(team_data).inserted_id


def update_team(collection, team_name, update_data):
    return collection.update_one({"team_name": team_name}, {"$set": update_data}).modified_count


def delete_team(collection, team_name):
    return collection.delete_one({"team_name": team_name}).deleted_count


def view_teams(collection, search_filter=None):
    if search_filter is None:
        search_filter = {}
    return list(collection.find(search_filter, {"_id": 0}))
