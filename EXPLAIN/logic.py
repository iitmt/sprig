from .save import DATA_DIR

SCORES_FILE = DATA_DIR / "scores.csv"
ALLOWED = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_"


def check_nickname(name):
    """Check the nickname the player typed.

    Returns two things: (ok, message)
    ok is True if the name is good. If not, message says what is wrong.
    """
    if type(name) != str:
        return False, "Nickname must be text."

    name = name.strip()

    if len(name) < 3:
        return False, "Too short: use at least 3 characters."
    elif len(name) > 12:
        return False, "Too long: use at most 12 characters."
    else:
        for letter in name:
            if letter not in ALLOWED:
                return False, "Use only English letters, numbers or _ (no spaces)."
        return True, "OK"


def count_stars(coins, total, damaged):
    """Give stars for a finished level.

    1 star for finishing.
    +1 star if you got every coin.
    +1 star if you were never hit.
    Wrong numbers raise ValueError.
    """
    if type(coins) != int or type(total) != int:
        raise ValueError("coins and total must be whole numbers")
    if coins < 0 or coins > total:
        raise ValueError("coins must be between 0 and total")

    stars = 1
    if coins == total:
        stars = stars + 1
    if damaged == False:
        stars = stars + 1
    return stars


def make_score_line(nickname, level, coins, total, time, stars):
    """Make one line for scores.csv, like: Sprig_fan,1,21,21,58.4,3"""
    ok, message = check_nickname(nickname)
    if not ok:
        raise ValueError(message)

    time = round(float(time), 1)
    parts = [nickname.strip(), str(level), str(coins), str(total), str(time), str(stars)]
    return ",".join(parts)


def parse_score_line(line):
    """Turn one line of scores.csv back into a dictionary.

    Returns None if the line is broken.
    """
    parts = line.strip().split(",")
    if len(parts) != 6:
        return None

    name = parts[0]
    ok, message = check_nickname(name)
    if not ok:
        return None

    try:
        level = int(parts[1])
        coins = int(parts[2])
        total = int(parts[3])
        time = float(parts[4])
        stars = int(parts[5])
    except ValueError:
        return None

    if level < 1 or coins < 0 or coins > total or time < 0:
        return None
    if stars < 1 or stars > 3:
        return None

    return {"name": name, "level": level, "coins": coins,
            "total": total, "time": time, "stars": stars}


def load_scores(path=SCORES_FILE):
    """Read all the lines in scores.csv.

    Returns (runs, bad):
      runs = list of dictionaries (one for each good line)
      bad  = how many broken lines we skipped
    """
    runs = []
    bad = 0
    try:
        file = open(path, "r", encoding="utf-8")
    except FileNotFoundError:
        return runs, bad

    for line in file:
        if line.strip() == "":
            continue
        run = parse_score_line(line)
        if run == None:
            bad = bad + 1
        else:
            runs.append(run)
    file.close()
    return runs, bad


def add_score(line, path=SCORES_FILE):
    """Write one line at the end of scores.csv."""
    path.parent.mkdir(exist_ok=True)
    file = open(path, "a", encoding="utf-8")
    file.write(line + "\n")
    file.close()
    return line


def is_better(a, b):
    """True if run a is better than run b.
    More stars wins. Same stars: more coins wins. Same coins: faster time wins."""
    if a["stars"] != b["stars"]:
        return a["stars"] > b["stars"]
    if a["coins"] != b["coins"]:
        return a["coins"] > b["coins"]
    return a["time"] < b["time"]


def best_run(runs, level):
    """Find the best run for one level. Returns None if nobody finished it."""
    best = None
    for run in runs:
        if run["level"] == level:
            if best == None or is_better(run, best):
                best = run
    return best


def format_time(seconds):
    """Show seconds as minutes:seconds, for example 75.3 -> '1:15.3'"""
    if seconds < 0:
        raise ValueError("time can't be negative")

    seconds = float(seconds)
    minutes = int(seconds // 60)
    rest = round(seconds - minutes * 60, 1)
    if rest < 10:
        return str(minutes) + ":0" + str(rest)
    return str(minutes) + ":" + str(rest)
