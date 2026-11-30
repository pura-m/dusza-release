from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile
import pytest

from tools.run_batch import build_results

ROOT = Path(__file__).resolve().parents[1]


def test_quiet_process_full_output(tmp_path):
    result = tmp_path / 'eredmény.txt'
    process = subprocess.run([sys.executable, str(ROOT / 'main.py'), '-q', str(ROOT / 'examples/input_001.txt'), str(result)], capture_output=True, timeout=20)
    assert process.returncode == 0 and process.stdout == b'' and process.stderr == b''
    assert result.read_bytes() == (ROOT / 'examples/expected_001.txt').read_bytes()


def test_quiet_without_site_packages(tmp_path):
    # -S: sem PySide6, sem más külső csomag nem érhető el.
    process = subprocess.run([sys.executable, '-S', str(ROOT / 'main.py'), '-q', str(ROOT / 'examples/input_video_complete.txt'), str(tmp_path / 'out')], capture_output=True, timeout=20)
    assert process.returncode == 0, process.stderr
    assert (tmp_path / 'out').read_text().endswith('13 print 4\nEOR\n')


def test_invalid_invocation_cannot_overwrite_input(tmp_path):
    input_file = tmp_path / 'input.txt'
    input_file.write_text('1 1\n>\n', encoding='utf-8')
    p = subprocess.run([sys.executable, str(ROOT / 'main.py'), '-q', str(input_file), str(input_file)], capture_output=True, timeout=20)
    assert p.returncode == 2 and input_file.read_text() == '1 1\n>\n'


def test_batch_archive_names_exact_contents_and_no_subfolder(tmp_path):
    inputs = tmp_path / 'inputs'
    inputs.mkdir()
    (inputs / 'input_001.txt').write_text('1 1\n>\n', encoding='utf-8')
    (inputs / 'input_002.txt').write_text('1 1\n>\nprint true\n', encoding='utf-8')
    (inputs / 'input_003.txt').write_text('1 1\n>\nwhile true\n', encoding='utf-8')
    target = tmp_path / 'results.zip'
    assert build_results(inputs, target) == ['output_001.txt', 'output_002.txt', 'output_003.txt']
    with ZipFile(target) as archive:
        assert archive.namelist() == ['output_001.txt', 'output_002.txt', 'output_003.txt']
        assert archive.read('output_001.txt') == b'EOR\n'
        assert archive.read('output_002.txt') == b'1 print true\nEOR\n'
        assert len(archive.read('output_003.txt').splitlines()) == 1001


def test_batch_failure_preserves_previous_archive(tmp_path):
    (tmp_path / 'input_001.txt').write_text('1 1\n>\nprint true\n', encoding='utf-8')
    (tmp_path / 'input_002.txt').write_text('1 1\n>\ninvalid syntax\n', encoding='utf-8')
    output = tmp_path / 'results.zip'
    output.write_bytes(b'previous')
    with pytest.raises(ValueError):
        build_results(tmp_path, output)
    assert output.read_bytes() == b'previous'


def test_batch_rejects_missing_sequence(tmp_path):
    (tmp_path / 'input_002.txt').write_text('1 1\n>\n', encoding='utf-8')
    with pytest.raises(ValueError):
        build_results(tmp_path, tmp_path / 'results.zip')


def test_hungarian_command_line_help():
    process = subprocess.run([sys.executable, '-X', 'utf8', str(ROOT / 'main.py'), '--help'], capture_output=True, timeout=20)
    help_text = process.stdout.decode('utf-8')
    assert process.returncode == 0
    assert 'Használat:' in help_text and 'Kapcsolók:' in help_text and 'Bemenetek:' in help_text
    assert 'usage:' not in help_text
