"""Beadandó project.zip: forrás, dokumentáció és az elkészült robot.exe."""
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from core.cli import HungarianParser


def package(target: Path) -> None:
    binary = ROOT / 'dist/robot.exe'
    if not binary.is_file():
        raise FileNotFoundError('Előbb futtasd a build.bat parancsot: a dist/robot.exe még nem létezik.')
    files: list[tuple[Path, str]] = [(binary, 'robot.exe')]
    for name in ['.gitattributes', '.gitignore', 'main.py', 'requirements.txt', 'requirements-dev.txt', 'pytest.ini', 'install.bat', 'build.bat', 'run.bat', 'pickaxe_tool.bat', 'README.md', 'build.md', 'ai.md', 'design.md']:
        files.append((ROOT / name, name))
    for folder in ['core', 'gui', 'services', 'tests', 'tools', 'examples', 'docs']:
        for path in sorted((ROOT / folder).rglob('*')):
            if path.is_file() and '__pycache__' not in path.parts and path.suffix not in ('.pyc', '.zip'):
                files.append((path, path.relative_to(ROOT).as_posix()))
    with ZipFile(target, 'w', ZIP_DEFLATED) as archive:
        for path, relative in files:
            archive.write(path, relative)


if __name__ == '__main__':
    parser = HungarianParser(description='A beadandó projekt csomagolása.')
    parser.add_argument('--output', type=Path, default=ROOT / 'dist/project.zip')
    args = parser.parse_args()
    package(args.output)
    print(f'Elkészült: {args.output.resolve()}')
