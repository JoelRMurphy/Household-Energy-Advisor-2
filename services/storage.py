
import json
import os

from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4


# STORAGE LOCATION

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = BASE_DIR / "data" / "smartadvisor.json"


# DEFAULT APPLICATION DATA

DEFAULT = {
    "meter_readings": [],
    "appliances": [],
    "bills": [],
    "alerts": [],
    "calculations": [],
    "settings": {}
}


COLLECTIONS = (
    "meter_readings",
    "appliances",
    "bills",
    "alerts",
    "calculations"
)


# LOAD SAVED DATA


def load_data():

    DATA_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if not DATA_FILE.exists():
        return {
            key: value.copy()
            for key, value in DEFAULT.items()
        }

    try:

        with DATA_FILE.open(
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

    except json.JSONDecodeError:

        # An existing empty file is treated
        # as having no saved records.
        if DATA_FILE.stat().st_size == 0:
            return {
                key: value.copy()
                for key, value in DEFAULT.items()
            }

        # Do not silently discard corrupted data.
        raise ValueError(
            "The SmartAdvisor JSON file contains "
            "invalid data. Check the file before "
            "continuing."
        )

    if not isinstance(data, dict):
        raise ValueError(
            "SmartAdvisor storage must contain "
            "a JSON object."
        )

    for key, value in DEFAULT.items():
        data.setdefault(
            key,
            value.copy()
        )

    return data


# SAVE APPLICATION DATA

def save_data(data):

    DATA_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temp_name = None

    try:

        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=DATA_FILE.parent,
            delete=False
        ) as temp:

            json.dump(
                data,
                temp,
                indent=2,
                ensure_ascii=False
            )

            temp_name = temp.name

        os.replace(
            temp_name,
            DATA_FILE
        )

    finally:

        if (
            temp_name
            and os.path.exists(temp_name)
        ):
            os.remove(temp_name)



# ADD A NEW RECORD

def add_record(collection, record):

    if collection not in COLLECTIONS:
        raise ValueError(
            f"Unknown collection: {collection}"
        )

    data = load_data()

    new_record = {
        **record,
        "id": str(uuid4())
    }

    data[collection].append(
        new_record
    )

    save_data(data)

    return new_record


# GET RECORDS

def get_records(collection):

    if collection not in COLLECTIONS:
        raise ValueError(
            f"Unknown collection: {collection}"
        )

    data = load_data()

    return data[collection]



# UPDATE AN EXISTING RECORD


def update_record(
    collection,
    record_id,
    updates
):

    if collection not in COLLECTIONS:
        raise ValueError(
            f"Unknown collection: {collection}"
        )

    data = load_data()

    for record in data[collection]:

        if record["id"] == record_id:

            record.update({
                key: value
                for key, value in updates.items()
                if key != "id"
            })

            save_data(data)

            return record

    return None


# DELETE A RECORD

def delete_record(
    collection,
    record_id
):

    if collection not in COLLECTIONS:
        raise ValueError(
            f"Unknown collection: {collection}"
        )

    data = load_data()

    original_count = len(
        data[collection]
    )

    data[collection] = [
        record
        for record in data[collection]
        if record["id"] != record_id
    ]

    if len(data[collection]) < original_count:

        save_data(data)

        return True

    return False


# UPDATE APPLICATION SETTINGS

def update_settings(settings):

    data = load_data()

    data["settings"].update(
        settings
    )

    save_data(data)

    return data["settings"]

