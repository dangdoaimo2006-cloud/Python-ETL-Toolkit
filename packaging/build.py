"""Tạo bản Windows chỉ kèm dữ liệu mẫu, không kèm dữ liệu cá nhân."""

import subprocess
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
ASSETS = (
    "config/settings.json",
    "data/input/customers.json",
    "data/input/orders.csv",
    "data/pipelines/demo.json",
    "README.md",
)


def create_archive(executable: Path, destination: Path):
    with ZipFile(destination, "w", ZIP_DEFLATED) as archive:
        archive.write(executable, "ETLFramework.exe")
        for name in ASSETS:
            archive.write(ROOT / name, name)
        archive.mkdir("data/output/")


def main():
    if sys.platform != "win32":
        raise SystemExit("Cần chạy trên Windows để tạo .exe")
    subprocess.run(
        [sys.executable, "-m", "PyInstaller", "packaging/etl_framework.spec"],
        cwd=ROOT, check=True,
    )
    dist = ROOT / "dist"
    create_archive(dist / "ETLFramework.exe", dist / "ETL_Framework_Windows.zip")


if __name__ == "__main__":
    main()
