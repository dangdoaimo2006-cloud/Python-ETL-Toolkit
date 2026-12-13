from pathlib import Path

root = Path(SPECPATH).parent
analysis = Analysis([str(root / "main.py")], pathex=[str(root)])
pyz = PYZ(analysis.pure)
exe = EXE(
    pyz, analysis.scripts, analysis.binaries, analysis.datas, [],
    name="ETLFramework", console=True, upx=False,
)
