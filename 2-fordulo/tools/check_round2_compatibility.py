"""Az első fordulós bemenetek naplóinak összevetése a fagyasztott results.zip-pel."""
import argparse
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.errors import SyntaxIssue
from services.application_controller import run_quiet


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs', type=Path)
    parser.add_argument('expected', type=Path)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    matches, rejected, failures = [], [], []
    with ZipFile(args.expected) as reference, TemporaryDirectory(prefix='minescript-compat-') as directory:
        expected_names = set(reference.namelist())
        paths = sorted(args.inputs.glob('input_*.txt'))
        if not paths:
            raise SystemExit('Nem találhatók input_*.txt bemenetek.')
        for path in paths:
            name = path.name.replace('input_', 'output_', 1)
            target = Path(directory) / name
            try:
                run_quiet(path, target)
            except SyntaxIssue as exc:
                if path.name == 'input_174.txt' and name not in expected_names and not target.exists():
                    rejected.append({'input': path.name, 'message': str(exc)})
                else:
                    failures.append({'input': path.name, 'error': str(exc)})
                continue
            if name not in expected_names or target.read_bytes() != reference.read(name):
                failures.append({'input': path.name, 'error': 'A napló eltér a fagyasztott kimenettől.'})
            else:
                matches.append(name)
        extra = expected_names - set(matches) - {f['input'].replace('input_', 'output_', 1) for f in failures}
        for name in sorted(extra):
            failures.append({'input': name, 'error': 'A referenciafájlhoz nem futott bemenet.'})
    report = {'input_count': len(paths), 'matching_outputs': len(matches),
              'known_invalid': rejected, 'failures': failures}
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
