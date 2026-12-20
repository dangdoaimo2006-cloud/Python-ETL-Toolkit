"""Tạo bản Windows chỉ kèm dữ liệu mẫu, không kèm dữ liệu cá nhân."""

import subprocess
import sys
import tempfile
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
    """Bundle the executable and the files required by the portable app."""
    if not executable.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp đã build: {executable}")
    with ZipFile(destination, "w", ZIP_DEFLATED) as archive:
        archive.write(executable, "ETLFramework.exe")
        for name in ASSETS:
            path = ROOT / name
            if not path.is_file():
                raise FileNotFoundError(f"Không tìm thấy tài sản đóng gói: {path}")
            archive.write(path, name)
        archive.writestr("data/output/", "")


def main():
    if sys.platform != "win32":
        raise SystemExit("Cần chạy trên Windows để tạo .exe")
    # OneDrive may keep the repository's build directory locked.  Build in a
    # fresh temporary work directory so repeated releases remain reliable.
    with tempfile.TemporaryDirectory(prefix="etl-pyinstaller-") as work:
        subprocess.run(
            [sys.executable, "-m", "PyInstaller", "--clean", "--workpath", work,
             "--distpath", str(ROOT / "dist"), "packaging/etl_framework.spec"],
            cwd=ROOT,
            check=True,
        )
    dist = ROOT / "dist"
    create_archive(dist / "ETLFramework.exe", dist / "ETL_Framework_Windows.zip")
    print(f"Created {dist / 'ETLFramework.exe'}")
    print(f"Created {dist / 'ETL_Framework_Windows.zip'}")


if __name__ == "__main__":
    main()
