import json
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"
SAVE_FILE = DATA_DIR / "save.json"


def default_data():
    """The data for a brand new player."""
    return {
        "unlocked": 1,
        "nickname": "",
        "total_coins": 0,
        "levels": {},
        "settings": {
            "fullscreen": False,
            "music": 4,
            "sfx": 6,
            "shake": True,
            "show_fps": False,
        },
    }


def load():
    """Read save.json. If it is missing or broken, start fresh."""
    data = default_data()
    try:
        file = open(SAVE_FILE, "r", encoding="utf-8")
        saved = json.load(file)
        file.close()
    except (OSError, ValueError):
        return data

    for key in saved:
        if key == "settings":
            for name in saved["settings"]:
                data["settings"][name] = saved["settings"][name]
        elif key in data:
            data[key] = saved[key]
    return data


def save(data):
    """Write the data to save.json."""
    try:
        DATA_DIR.mkdir(exist_ok=True)
        file = open(SAVE_FILE, "w", encoding="utf-8")
        json.dump(data, file, indent=2)
        file.close()
    except OSError as error:
        print("Could not save:", error)


def reset_progress(data):
    """Delete progress but keep the settings."""
    settings = data["settings"]
    data.clear()
    data.update(default_data())
    data["settings"] = settings
    save(data)


def record_level(data, index, stars, coins, time):
    """Keep the best result for a level and open the next level."""
    key = str(index + 1)
    old = data["levels"].get(key)

    if old == None:
        data["levels"][key] = {"stars": stars, "coins": coins, "time": round(time, 1)}
    else:
        if stars > old["stars"]:
            old["stars"] = stars
        if coins > old["coins"]:
            old["coins"] = coins
        if time < old["time"]:
            old["time"] = round(time, 1)

    if data["unlocked"] < index + 2:
        data["unlocked"] = index + 2
    data["total_coins"] = data["total_coins"] + coins
    save(data)
