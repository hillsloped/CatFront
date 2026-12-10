
import json
import platform

SAVE_COUNT = 5
SAVE_KEY = "catfront_saves"
ACTIVE_KEY = "catfront_active"


def empty_save():
    return {
        "owned_cats": ["cat"],
        "loadout": ["cat"] + [None] * 9,
        "completed_levels": []
    }


def _storage():
    return platform.window.localStorage


def load_slots():
    raw = _storage().getItem(SAVE_KEY)

    if raw:
        try:
            slots = json.loads(raw)
            if isinstance(slots, list) and len(slots) == SAVE_COUNT:
                return slots
        except (ValueError, TypeError):
            pass

    return [None] * SAVE_COUNT


def save_slots(slots):
    _storage().setItem(SAVE_KEY, json.dumps(slots))


def get_active_slot():
    value = _storage().getItem(ACTIVE_KEY)

    try:
        index = int(value)
        return index if 0 <= index < SAVE_COUNT else None
    except (TypeError, ValueError):
        return None


def set_active_slot(index):
    if index is None:
        _storage().removeItem(ACTIVE_KEY)
    elif 0 <= index < SAVE_COUNT:
        _storage().setItem(ACTIVE_KEY, str(index))


def create_save(slots, index):
    if not 0 <= index < SAVE_COUNT or slots[index] is not None:
        return False

    slots[index] = empty_save()
    save_slots(slots)
    return True


def overwrite_save(slots, index, progress):
    if not 0 <= index < SAVE_COUNT or slots[index] is None:
        return False

    slots[index] = {
        "owned_cats": list(progress["owned_cats"]),
        "loadout": list(progress["loadout"]),
        "completed_levels": list(progress["completed_levels"])
    }

    save_slots(slots)
    return True


def reset_save(slots, index):
    if not 0 <= index < SAVE_COUNT:
        return False

    slots[index] = None
    save_slots(slots)

    if get_active_slot() == index:
        set_active_slot(None)

    return True


def load_save(slots, index):
    if not 0 <= index < SAVE_COUNT or slots[index] is None:
        return None

    set_active_slot(index)
    return {
        "owned_cats": list(slots[index]["owned_cats"]),
        "loadout": list(slots[index]["loadout"]),
        "completed_levels": list(slots[index]["completed_levels"])
    }
