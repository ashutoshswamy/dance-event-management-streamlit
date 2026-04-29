"""MongoDB connection utilities for Dance Event Management System."""

import certifi
from pymongo import ASCENDING, MongoClient
from pymongo.errors import (
    ConfigurationError,
    ConnectionFailure,
    OperationFailure,
    PyMongoError,
    ServerSelectionTimeoutError,
)

MONGO_URI = "mongodb+srv://ashutosh:ashu2007@danceeventmanagement.mw3djjx.mongodb.net/?appName=danceeventmanagement"
DB_NAME = "dance_event_management"
COLLECTIONS = ["participants", "teams", "events", "judges", "scores", "results"]


def get_database(uri=MONGO_URI, db_name=DB_NAME):
    """Connect to MongoDB Atlas and return database instance."""
    try:
        client = MongoClient(
            uri,
            serverSelectionTimeoutMS=15000,
            connectTimeoutMS=15000,
            retryWrites=True,
            tls=True,
            tlsCAFile=certifi.where(),
        )
        client.admin.command("ping")
        db = client[db_name]
        initialize_database(db)
        return db
    except ServerSelectionTimeoutError as exc:
        raise RuntimeError(
            "Unable to reach MongoDB Atlas server. This is usually DNS/firewall/VPN "
            f"issue.\nDetails: {exc}"
        ) from exc
    except OperationFailure as exc:
        raise RuntimeError(
            "MongoDB Atlas authentication/authorization failed. Verify username, "
            f"password, and user roles.\nDetails: {exc}"
        ) from exc
    except (ConnectionFailure, ConfigurationError, PyMongoError) as exc:
        raise RuntimeError(
            "Unable to connect to MongoDB Atlas.\n" f"Details: {exc}"
        ) from exc


def initialize_database(db):
    """Ensure required collections and indexes are present."""
    existing = set(db.list_collection_names())
    for name in COLLECTIONS:
        if name not in existing:
            db.create_collection(name)
    ensure_indexes(db)


def ensure_indexes(db):
    """Create indexes for common search fields."""
    db.participants.create_index([("name", ASCENDING)], name="idx_participant_name")
    db.scores.create_index(
        [("participant_name", ASCENDING)], name="idx_score_participant"
    )


def get_collections(db):
    """Return all project collections in a dictionary."""
    return {name: db[name] for name in COLLECTIONS}
