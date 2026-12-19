import os
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

from EXPLAIN import logic, save
from GAME.art import shade
from GAME.audio import RATE, make_wind
from GAME.level import Level

TEST_FOLDER = ROOT / "EXPLAIN" / "test_files"


def gives_value_error(function, *inputs):
    try:
        function(*inputs)
    except ValueError:
        return True
    return False


def delete_if_there(path):
    if path.exists():
        os.remove(path)


def test_check_nickname():
    assert logic.check_nickname("Sprig_fan")[0] == True
    assert logic.check_nickname("abc")[0] == True
    assert logic.check_nickname("abcdefghijkl")[0] == True
    assert logic.check_nickname("ab")[0] == False
    assert logic.check_nickname("abcdefghijklm")[0] == False
    assert logic.check_nickname("my name")[0] == False
    assert logic.check_nickname("")[0] == False
    assert logic.check_nickname(None)[0] == False
    assert "short" in logic.check_nickname("ab")[1]


def test_count_stars():
    assert logic.count_stars(10, 21, True) == 1
    assert logic.count_stars(21, 21, False) == 3
    assert logic.count_stars(0, 0, True) == 2
    assert gives_value_error(logic.count_stars, 22, 21, False)
    assert gives_value_error(logic.count_stars, -1, 21, False)
    assert gives_value_error(logic.count_stars, "5", 21, False)


def test_make_score_line():
    assert logic.make_score_line("Sprig_fan", 1, 21, 21, 58.44, 3) == "Sprig_fan,1,21,21,58.4,3"
    assert logic.make_score_line("abc", 3, 0, 24, 0, 1) == "abc,3,0,24,0.0,1"
    assert gives_value_error(logic.make_score_line, "x", 1, 1, 1, 1, 1)


def test_parse_score_line():
    run = logic.parse_score_line("Sprig_fan,1,21,21,58.4,3\n")
    assert run["name"] == "Sprig_fan"
    assert run["coins"] == 21
    assert run["time"] == 58.4
    assert logic.parse_score_line("abc,1,0,0,0.0,1")["coins"] == 0
    assert logic.parse_score_line("abc,1,5,4,10,2") == None
    assert logic.parse_score_line("abc,1,five,21,10,2") == None
    assert logic.parse_score_line("abc,1,5") == None
    assert logic.parse_score_line("abc,1,5,21,10,4") == None


def test_load_and_add_scores():
    TEST_FOLDER.mkdir(exist_ok=True)
    path = TEST_FOLDER / "scores.csv"
    delete_if_there(path)

    assert logic.load_scores(path) == ([], 0)

    logic.add_score("Sprig_fan,1,21,21,58.4,3", path)
    logic.add_score("abc,2,7,21,80.0,1", path)
    file = open(path, "a")
    file.write("this line is broken\n")
    file.close()

    runs, bad = logic.load_scores(path)
    assert len(runs) == 2
    assert bad == 1
    assert runs[1]["name"] == "abc"
    delete_if_there(path)


def test_best_run():
    runs = [logic.parse_score_line("aaa,1,20,21,40.0,2"),
            logic.parse_score_line("bbb,1,21,21,70.0,3"),
            logic.parse_score_line("ccc,1,21,21,65.0,3"),
            logic.parse_score_line("ddd,2,5,21,30.0,1")]
    assert logic.best_run(runs, 1)["name"] == "ccc"
    assert logic.best_run(runs, 2)["name"] == "ddd"
    assert logic.best_run(runs, 3) == None
    assert logic.best_run([], 1) == None


def test_format_time():
    assert logic.format_time(75.3) == "1:15.3"
    assert logic.format_time(0) == "0:00.0"
    assert logic.format_time(60) == "1:00.0"
    assert gives_value_error(logic.format_time, -1)


def test_record_level():
    real_file = save.SAVE_FILE
    real_folder = save.DATA_DIR
    TEST_FOLDER.mkdir(exist_ok=True)
    save.SAVE_FILE = TEST_FOLDER / "save.json"
    save.DATA_DIR = TEST_FOLDER
    delete_if_there(save.SAVE_FILE)
    try:
        data = save.load()
        assert data["unlocked"] == 1

        save.record_level(data, 0, 2, 15, 60.0)
        assert data["unlocked"] == 2
        assert data["levels"]["1"]["stars"] == 2

        save.record_level(data, 0, 1, 10, 50.0)
        assert data["levels"]["1"]["stars"] == 2
        assert data["levels"]["1"]["time"] == 50.0

        assert save.load()["levels"]["1"]["coins"] == 15

        file = open(save.SAVE_FILE, "w")
        file.write("{ broken json")
        file.close()
        assert save.load()["unlocked"] == 1
    finally:
        delete_if_there(save.SAVE_FILE)
        save.SAVE_FILE = real_file
        save.DATA_DIR = real_folder


def test_level():
    level = Level("1-sunny-meadow.txt")
    assert level.name == "Sunny Meadow"
    assert level.h == 13
    assert level.coin_total == 21
    assert level.solid(0, 11) == True
    assert level.solid(0, 5) == False
    assert level.solid(-1, 5) == True
    assert level.solid(0, 99) == False

    letters = []
    for spawn in level.spawns:
        letters.append(spawn[0])
    assert "P" in letters
    assert "F" in letters

    try:
        Level("no-such-level.txt")
        assert False, "should have failed"
    except FileNotFoundError:
        pass


def test_make_wind():
    assert len(make_wind(1)) == RATE
    assert len(make_wind(0.1)) == 2205
    assert gives_value_error(make_wind, 0)


def test_shade():
    assert shade((100, 100, 100), 0.5) == (177, 177, 177)
    assert shade((100, 100, 100), 0) == (100, 100, 100)
    assert shade((100, 100, 100), -1) == (0, 0, 0)
    try:
        shade("red", 0.5)
        assert False, "should have failed"
    except TypeError:
        pass


ALL_TESTS = [test_check_nickname, test_count_stars, test_make_score_line,
             test_parse_score_line, test_load_and_add_scores, test_best_run,
             test_format_time, test_record_level, test_level,
             test_make_wind, test_shade]


def main():
    lines = []
    passed = 0
    failed = 0
    for test in ALL_TESTS:
        try:
            test()
            lines.append("PASS  " + test.__name__)
            passed = passed + 1
        except Exception as error:
            lines.append("FAIL  " + test.__name__ + "   " + repr(error))
            failed = failed + 1

    lines.append("")
    lines.append(str(passed) + " passed, " + str(failed) + " failed")
    report = "\n".join(lines)
    print(report)

    file = open(ROOT / "EXPLAIN" / "test_report.txt", "w", encoding="utf-8")
    file.write(report + "\n")
    file.close()


main()
