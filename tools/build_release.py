import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT.parent / "Sprig-release"
SKIP = {"__pycache__", "data", "docs", ".git", "test_files", "test_report.txt"}
ONLY_FOR_CODE = {"tools", "website", "Play Sprig.bat", "README.md", ".gitignore", ".gitattributes",
                 "test_sprig.py", "icon.ico"}


def project_files(skip):
    files = []
    for path in sorted(ROOT.rglob("*")):
        parts = set(path.relative_to(ROOT).parts)
        if path.is_file() and not parts & skip:
            files.append(path)
    return files


def make_zip(name, files):
    with zipfile.ZipFile(OUT / name, "w", zipfile.ZIP_DEFLATED) as z:
        for path in files:
            info = zipfile.ZipInfo("Sprig/" + path.relative_to(ROOT).as_posix())
            info.create_system = 3
            mode = 0o644
            if path.suffix == ".command":
                mode = 0o755
            info.external_attr = (0o100000 | mode) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, path.read_bytes())
    print("Wrote", OUT / name)


def make_windows():
    work = Path(tempfile.mkdtemp())
    subprocess.run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--onefile", "--windowed",
                    "--log-level", "WARN", "--name", "Sprig", "--icon", str(ROOT / "icon.ico"),
                    "--paths", str(ROOT),
                    "--add-data", str(ROOT / "levels") + os.pathsep + "levels",
                    "--add-data", str(ROOT / "icon.png") + os.pathsep + ".",
                    "--distpath", str(work / "dist"), "--workpath", str(work / "build"),
                    "--specpath", str(work), str(ROOT / "tools" / "windows_start.py")], check=True)
    with zipfile.ZipFile(OUT / "Sprig-Windows.zip", "w", zipfile.ZIP_DEFLATED) as z:
        z.write(work / "dist" / "Sprig.exe", "Sprig/Sprig.exe")
    shutil.rmtree(work)
    print("Wrote", OUT / "Sprig-Windows.zip")


def main():
    OUT.mkdir(exist_ok=True)
    make_zip("Sprig-Mac.zip", project_files(SKIP | ONLY_FOR_CODE))
    make_zip("Sprig-Code.zip", project_files(SKIP))
    make_windows()


main()
