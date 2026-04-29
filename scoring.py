"""Score and winner calculation module."""


def insert_score(collection, score_data):
    """Insert a score document."""
    return collection.insert_one(score_data).inserted_id


def update_score(collection, participant_name, judge_name, round_name, update_data):
    """Update a score document using composite key fields."""
    filter_doc = {
        "participant_name": participant_name,
        "judge_name": judge_name,
        "round": round_name,
    }
    return collection.update_one(filter_doc, {"$set": update_data}).modified_count


def delete_score(collection, participant_name, judge_name, round_name):
    """Delete one score document using composite key fields."""
    filter_doc = {
        "participant_name": participant_name,
        "judge_name": judge_name,
        "round": round_name,
    }
    return collection.delete_one(filter_doc).deleted_count


def view_scores(collection, search_filter=None):
    """View score records."""
    if search_filter is None:
        search_filter = {}
    return list(collection.find(search_filter, {"_id": 0}))


def calculate_average_score(scores_collection):
    """Return category-wise participant average scores using aggregation."""
    pipeline = [
        {
            "$group": {
                "_id": {
                    "participant_name": "$participant_name",
                    "category": "$category",
                },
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
    return list(scores_collection.aggregate(pipeline))


def determine_winners(scores_collection, results_collection):
    """Compute and persist average scores, then return winners category-wise."""
    averages = calculate_average_score(scores_collection)

    results_collection.delete_many({})
    if averages:
        results_collection.insert_many(averages)

    winners_pipeline = [
        {"$sort": {"category": 1, "average_score": -1}},
        {
            "$group": {
                "_id": "$category",
                "winner": {"$first": "$participant_name"},
                "top_score": {"$first": "$average_score"},
            }
        },
        {
            "$project": {
                "_id": 0,
                "category": "$_id",
                "winner": 1,
                "top_score": 1,
            }
        },
    ]
    winners = list(results_collection.aggregate(winners_pipeline))
    return averages, winners


# Backward-compatible alias
add_score = insert_score
calculate_results = determine_winners
