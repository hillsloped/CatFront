
import json
import os
import sys

SAVE_COUNT = 5
SAVE_KEY = "catfront_saves"
ACTIVE_KEY = "catfront_active"

SAVE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "saves")
SAVE_FILE = os.path.join(SAVE_DIR, "saves.json")


def empty_save():
    return {
        "owned_cats": ["cat"],
        "loadout": ["cat"] + [None] * 9,
        "completed_levels": []
    }


def _browser_storage():
    if sys.platform == "emscripten":
        import platform
        return platform.window.localStorage
    return None


def load_slots():
    storage = _browser_storage()

    if storage is not None:
        raw = storage.getItem(SAVE_KEY)
        if raw:
            try:
                slots = json.loads(raw)
                if isinstance(slots, list) and len(slots) == SAVE_COUNT:
                    return slots
            except (ValueError, TypeError):
                pass
    else:
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as file:
                slots = json.load(file)
            if isinstance(slots, list) and len(slots) == SAVE_COUNT:
                return slots
        except (FileNotFoundError, ValueError, TypeError):
            pass

    return [None] * SAVE_COUNT


def save_slots(slots):
    data = json.dumps(slots)
    storage = _browser_storage()

    if storage is not None:
        storage.setItem(SAVE_KEY, data)
    else:
        os.makedirs(SAVE_DIR, exist_ok=True)
        with open(SAVE_FILE, "w", encoding="utf-8") as file:
            file.write(data)


def get_active_slot():
    storage = _browser_storage()

    if storage is not None:
        value = storage.getItem(ACTIVE_KEY)
        return int(value) if value is not None else None

    slots = load_slots()
    return None


def set_active_slot(index):
    storage = _browser_storage()

    if storage is not None:
        storage.setItem(ACTIVE_KEY, str(index))


def create_save(slots, index):
    if slots[index] is not None:
        return False

    slots[index] = empty_save()
    save_slots(slots)
    return True


def overwrite_save(slots, index, progress):
    if slots[index] is None:
        return False

    slots[index] = {
        "owned_cats": list(progress["owned_cats"]),
        "loadout": list(progress["loadout"]),
        "completed_levels": list(progress["completed_levels"])
    }
    save_slots(slots)
    return True


def reset_save(slots, index):
    slots[index] = None
    save_slots(slots)


def load_save(slots, index):
    if slots[index] is None:
        return None

    set_active_slot(index)
    return slots[index].copy()
