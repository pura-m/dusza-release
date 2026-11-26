"""Beadandó project.zip: forrás, dokumentáció és az elkészült robot.exe."""
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from core.cli import HungarianParser

ARCHIVE_README = """# MineScript IDE és robotszimulátor

## A csomag tartalma

- `bin/robot.exe`: önálló Windows-alkalmazás, beépített Python- és Qt-futtatókörnyezettel.
- `forras/`: teljes fejlesztői projekt, forráskód, tesztek, példák, dokumentáció,
  grafikai állományok és licencek, telepítési és összeállítási segédprogramok.
- `build.md`: a használt környezet és az újrafordítás lépései.
- `ai.md`: a mesterséges intelligencia használatának leírása.

## Indítás

Bontsd ki a teljes ZIP-et. A `bin/robot.exe` dupla kattintással, Python telepítése
nélkül indítható. PowerShellben, a kibontott csomag gyökeréből:

```powershell
.\\bin\\robot.exe forras\\examples\\input_video.txt output_video.txt
.\\bin\\robot.exe -q forras\\examples\\input_001.txt output_001.txt
```

Az első parancs az IDE-t nyitja meg; a második csendes módban végrehajtja a
programot, kiírja a naplót, majd kilép. A felület használatát az alkalmazás Súgója
és a `forras/README.md` ismerteti.

## Újrafordítás

A `forras` mappában futtasd az `install.bat`, majd a `build.bat` fájlt.
Az eredmény `forras/dist/robot.exe`. Részletek: [build.md](build.md).
A teljes fejlesztői mappa saját dokumentációt is tartalmaz; a kötelező build- és
MI-leírás az áttekinthetőség kedvéért a ZIP gyökerében is megtalálható.

A bemutatóvideó (`bemutato.mp4`) és a hivatalos tesztkimenetek (`results.zip`)
külön beadandók, nem részei ennek a programcsomagnak.
"""


def package(target: Path) -> None:
    binary = ROOT / 'dist/robot.exe'
    if not binary.is_file():
        # A kibontott beadandóban a kész bináris a forrás melletti bin mappában van.
        binary = ROOT.parent / 'bin/robot.exe'
    if not binary.is_file():
        raise FileNotFoundError('Előbb futtasd a build.bat parancsot: a dist/robot.exe még nem létezik.')
    files: list[tuple[Path, str]] = [(binary, 'bin/robot.exe')]
    for name in ['build.md', 'ai.md']:
        files.append((ROOT / name, name))
    for name in ['.gitattributes', '.gitignore', 'main.py', 'requirements.txt', 'requirements-dev.txt', 'pytest.ini', 'install.bat', 'build.bat', 'run.bat', 'README.md', 'build.md', 'ai.md', 'design.md']:
        files.append((ROOT / name, f'forras/{name}'))
    for folder in ['core', 'gui', 'services', 'tests', 'tools', 'examples', 'docs']:
        for path in sorted((ROOT / folder).rglob('*')):
            if path.is_file() and '__pycache__' not in path.parts and path.suffix not in ('.pyc', '.zip'):
                files.append((path, f'forras/{path.relative_to(ROOT).as_posix()}'))
    target.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(target, 'w', ZIP_DEFLATED) as archive:
        archive.writestr('README.md', ARCHIVE_README.encode('utf-8'))
        for path, relative in files:
            archive.write(path, relative)


if __name__ == '__main__':
    parser = HungarianParser(description='A beadandó projekt csomagolása.')
    parser.add_argument('--output', type=Path, default=ROOT / 'dist/project.zip')
    args = parser.parse_args()
    package(args.output)
    print(f'Elkészült: {args.output.resolve()}')
