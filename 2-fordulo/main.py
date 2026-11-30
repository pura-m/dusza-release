"""MineScript IDE és robotszimulátor parancssori belépési pontja."""
from pathlib import Path
import sys

from core.cli import HungarianParser
from core.errors import FATAL_MINING_ERRORS, SyntaxIssue
from services.application_controller import run_quiet


def main(argv: list[str] | None = None) -> int:
    parser = HungarianParser(description='MineScript fejlesztői környezet és robotszimulátor.')
    parser.add_argument('-q', action='store_true', help='Csendes futtatás grafikus felület nélkül.')
    parser.add_argument('input', nargs='?', metavar='bemenet.txt', help='A térképet és programot tartalmazó bemenet.')
    parser.add_argument('output', nargs='?', metavar='kimenet.txt', help='A futás naplófájlja.')
    args = parser.parse_args(argv)
    if bool(args.input) != bool(args.output) or (args.q and not args.input):
        parser.error('')
    try:
        if args.input and Path(args.input).resolve() == Path(args.output).resolve():
            raise ValueError('A bemeneti és kimeneti fájl nem lehet ugyanaz.')
        if args.q:
            engine = run_quiet(args.input, args.output)
            return 1 if engine.error and engine.error.code in FATAL_MINING_ERRORS else 0
        # A Qt csak normál módban importálódik; -q standard library alapon működik.
        from gui.main_window import launch
        return launch(args.input, args.output)
    except (OSError, ValueError, SyntaxIssue) as exc:
        if sys.stderr is not None:
            print(f'Hiba: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
