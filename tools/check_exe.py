"""A kész bináris tesztje rögzített, függetlenül megadott naplókkal."""
from pathlib import Path
import json
import subprocess
import shutil
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    binary = ROOT / 'dist/robot.exe'
    cases = [
        ('ures', '', 'EOR\n'),
        ('print', 'print true\nprint 0\n', '1 print true\n2 print 0\nEOR\n'),
        ('nem_inicializalt', 'print x\n', '1 print E_UNINITIALIZED\nEOR\n'),
        ('tipusvaltas', 'set x to 1\nset x to true\n', '1\n2 E_TYPE_MISMATCH\nEOR\n'),
        ('feltetel', 'if 1\n', '1 E_NON_BOOL_CONDITION\nEOR\n'),
        ('operandus', 'set x to false + y\n', '1 E_BAD_OPERAND\nEOR\n'),
        ('fal', 'step forward 1\n', '1 step forward 1 E_BEDROCK_HIT\nEOR\n'),
        ('nincs_arany', 'mine here\n', '1 mine here E_NO_GOLD\nEOR\n'),
        ('parameter', 'turn by false\n', '1 turn by false E_BAD_ARG\nEOR\n'),
        ('else', 'if false\n  print 1\nelse\n  print 2\n', '1\n3\n4 print 2\nEOR\n'),
        ('szenzor', 'set x to isThere 1\nprint x\n', '1 isThere 1 true\n2 print true\nEOR\n'),
        ('pontosan_1000', 'print 1\n' * 1000, ''.join(f'{n} print 1\n' for n in range(1, 1001)) + 'EOR\n'),
        ('limit', 'while true\n', '1\n' * 1000 + 'INSTRUCTION_COUNT_LIMIT_EXCEEDED\n'),
        ('nagy_egesz', 'set x to 100\n' + 'set x to x * x\n' * 12 + 'print x\n', ''.join(f'{n}\n' for n in range(1, 14)) + '14 print 1' + '0' * 8192 + '\nEOR\n'),
    ]
    results = []
    with TemporaryDirectory(prefix='minescript-exe-') as folder:
        temp = Path(folder)
        binary = Path(shutil.copy2(binary, temp / 'robot.exe'))
        for name, source, expected in cases:
            input_path, output_path = temp / f'{name}.txt', temp / f'{name}_out.txt'
            input_path.write_text('1 1\n>\n' + source, encoding='utf-8')
            process = subprocess.run([str(binary), '-q', str(input_path), str(output_path)], cwd=temp, capture_output=True, timeout=60)
            assert process.returncode == 0, (name, process.stderr)
            assert process.stdout == b'' and process.stderr == b'', (name, process.stdout, process.stderr)
            assert output_path.read_bytes() == expected.encode('utf-8'), name
            results.append(name)
        process = subprocess.run([str(binary), '-q', str(ROOT / 'examples/input_001.txt'), str(temp / 'official.txt')], cwd=temp, capture_output=True, timeout=60)
        assert process.returncode == 0 and process.stderr == b''
        assert (temp / 'official.txt').read_bytes() == (ROOT / 'examples/expected_001.txt').read_bytes()
        results.append('hivatalos_naplopelda')
    result_path = ROOT / '.work/exe-verification.json'
    result_path.parent.mkdir(exist_ok=True)
    result_path.write_text(json.dumps({'passed': len(results), 'cases': results}, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'{len(results)} EXE-integrációs teszt sikeres.')


if __name__ == '__main__':
    main()
