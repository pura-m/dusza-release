"""A versenybemenetekből results.zip készítése, változatlan csendes motorral."""
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from services.application_controller import run_quiet
from core.cli import HungarianParser


def build_results(input_dir: Path, archive: Path, executable: Path | None = None) -> list[str]:
    inputs = sorted((p for p in input_dir.iterdir() if p.is_file() and re.fullmatch(r'input_[0-9]+\.txt', p.name)), key=lambda p: int(p.stem.split('_')[1]))
    if not inputs:
        raise ValueError('Nem található input_001.txt, input_002.txt stb. a bemeneti mappában.')
    numbers = [int(p.stem.split('_')[1]) for p in inputs]
    if numbers != list(range(1, len(inputs) + 1)):
        raise ValueError('A bemenetek sorszámozása 1-től induljon, kihagyás és ismétlés nélkül.')
    names: list[str] = []
    archive = archive.resolve()
    if executable is not None:
        executable = executable.resolve(strict=True)
    # Hiba esetén a korábbi results.zip megmarad; csak teljes siker után cseréljük.
    with TemporaryDirectory(prefix='minescript-results-', dir=archive.parent) as temporary:
        temp = Path(temporary)
        for input_path in inputs:
            name = input_path.name.replace('input_', 'output_', 1)
            target = temp / name
            if executable is None:
                run_quiet(input_path, target)
            else:
                process = subprocess.run([str(executable), '-q', str(input_path.resolve()), str(target)], capture_output=True, timeout=120)
                if process.returncode != 0 or not target.exists():
                    detail = process.stderr.decode('utf-8', errors='replace')
                    raise RuntimeError(f'Sikertelen futtatás: {input_path.name}. {detail}')
            names.append(name)
        packaged = temp / 'results.zip'
        with ZipFile(packaged, 'w', ZIP_DEFLATED) as bundle:
            for name in names:
                bundle.write(temp / name, arcname=name)
        packaged.replace(archive)
    return names


def main() -> int:
    parser = HungarianParser(description='Versenybemenetek futtatása és results.zip készítése.')
    parser.add_argument('input_dir', type=Path, help='A sorszámozott bemenetek mappája.')
    parser.add_argument('--zip', type=Path, default=Path('results.zip'), help='Az elkészítendő ZIP fájl.')
    parser.add_argument('--exe', type=Path, help='Opcionálisan a lefordított robot.exe futtatása a Python-motor helyett.')
    args = parser.parse_args()
    try:
        names = build_results(args.input_dir, args.zip, args.exe)
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as exc:
        print(f'Hiba: {exc}', file=sys.stderr)
        return 2
    print(f'{len(names)} bemenet feldolgozva. Elkészült: {args.zip.resolve()}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
