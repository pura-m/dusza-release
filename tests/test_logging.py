from pathlib import Path
from core.interpreter import Interpreter
from core.logger import RunLogger
from core.maze import read_input, parse_input
from core.parser import parse

ROOT = Path(__file__).resolve().parents[1]


def test_official_example():
    document = read_input(ROOT / 'examples/input_001.txt')
    engine = Interpreter(parse(document.source), document.maze)
    engine.run()
    assert engine.logger.text == (ROOT / 'examples/expected_001.txt').read_text(encoding='utf-8')


def test_each_step_is_visible_and_rerun_truncates(tmp_path):
    output = tmp_path / 'output.txt'
    maze = parse_input('1 1\n>\n').maze
    engine = Interpreter(parse('print 0\nprint false\n'), maze, RunLogger(output))
    assert output.read_bytes() == b''
    engine.step()
    assert output.read_bytes() == b'1 print 0\n'
    engine.step()
    assert output.read_bytes() == b'1 print 0\n2 print false\nEOR\n'
    again = Interpreter(parse(''), maze, RunLogger(output))
    assert again.done and output.read_bytes() == b'EOR\n'


def test_stop_idempotent_no_extra_steps(tmp_path):
    engine = Interpreter(parse('while true\n'), parse_input('1 1\n>\n').maze, RunLogger(tmp_path / 'o'))
    engine.step()
    engine.stop()
    engine.stop()
    assert engine.step() is None
    assert engine.logger.text == '1\nEOR\n'
