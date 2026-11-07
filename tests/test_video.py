from collections import deque
from pathlib import Path

from core.editor import BlockDocument
from core.interpreter import Interpreter
from core.maze import read_input
from core.parser import parse

ROOT = Path(__file__).resolve().parents[1]


def find_line(document, text):
    return next(i for i, line in enumerate(document.source.splitlines(), 1) if line.strip() == text)


def build_video():
    d = BlockDocument()

    def insert(source, anchor=None, where='end'):
        d.insert(parse(source).statements[0], find_line(d, anchor) if anchor else None, where)

    insert('while megy')  # 3.1
    insert('print count', 'while megy', 'after')  # 3.2
    insert('if arany\nelse', 'while megy', 'body')  # 3.3
    insert('step forward 1', 'if arany', 'body')  # 3.4
    insert('step forward 1', 'if arany', 'else')
    insert('mine here', 'step forward 1', 'after')  # 3.5
    insert('set count to count + 1', 'mine here', 'after')  # 3.6
    insert('set arany to isThere 2', 'if arany', 'before')  # 3.7
    insert('set fal to isThere 1', 'if arany', 'after')  # 3.8
    insert('set megy to not fal', 'set fal to isThere 1', 'after')
    insert('set megy to true', 'while megy', 'before')  # 3.9
    insert('set count to 0', 'set megy to true', 'before')
    return d


def test_video_3_non_linear_build_exact_source():
    assert build_video().source == read_input(ROOT / 'examples/input_video_complete.txt').source


def test_video_4_5_6_run_and_debug_same_state_and_logs():
    source = build_video().source
    input_doc = read_input(ROOT / 'examples/input_video.txt')
    normal = Interpreter(parse(source), input_doc.maze)
    normal.run()
    stepped = Interpreter(parse(source), input_doc.maze)
    while not stepped.done:
        before = stepped.count
        next_line = stepped.next_line
        entry = stepped.step()
        assert entry.line == next_line and stepped.count == before + 1
    assert stepped.logger.text == normal.logger.text
    assert stepped.robot.gold == normal.robot.gold == 4
    assert (stepped.robot.row, stepped.robot.col, stepped.robot.sensor) == (2, 8, 1)
    assert stepped.runtime.console == ['4']
    assert (2, 9) in stepped.robot.discovered


def test_video_7_manual_all_gold_and_wall(app, tmp_path):
    from services.execution_controller import ExecutionController
    document = read_input(ROOT / 'examples/input_video_complete.txt')
    controller = ExecutionController(document.maze, tmp_path / 'out.txt')
    controller.start(parse(document.source), debug=True)
    while controller.robot.cells[controller.robot.row][controller.robot.col] != '@':
        controller.advance()
    controller.manual('mine')
    log = (tmp_path / 'out.txt').read_bytes()
    assert controller.engine.done and controller.robot.gold == 1
    robot = controller.robot
    while robot.gold < robot.maze.gold_count:
        start = robot.row, robot.col
        queue = deque([(start, [])])
        seen = {start}
        route = None
        while queue:
            (row, col), steps = queue.popleft()
            if robot.cells[row][col] == '@':
                route = steps
                break
            for direction, (dr, dc) in enumerate([(-1, 0), (0, -1), (1, 0), (0, 1)]):
                pos = row + dr, col + dc
                if robot.inside(*pos) and robot.cells[pos[0]][pos[1]] != '#' and pos not in seen:
                    seen.add(pos)
                    queue.append((pos, steps + [direction]))
        assert route is not None, 'Minden aranynak elérhetőnek kell lennie a videó térképén.'
        for direction in route:
            while robot.direction != direction:
                controller.manual('left')
            controller.manual('forward')
        controller.manual('mine')
    assert robot.gold == 8
    for _ in range(20):
        controller.manual('forward')
    assert robot.sensor == 1 and (tmp_path / 'out.txt').read_bytes() == log


def test_video_8_runtime_demonstrations():
    document = read_input(ROOT / 'examples/input_video_complete.txt')
    no_gold = Interpreter(parse(document.source + 'mine here\n'), document.maze)
    no_gold.run()
    assert no_gold.error.code == 'E_NO_GOLD'
    limited = Interpreter(parse(document.source + 'while true\n  print 1\n'), document.maze)
    limited.run()
    assert limited.reason == 'limit' and len(limited.logger.lines) == 1001


def test_video_8_temporary_changes_through_real_block_dialogs(app, tmp_path):
    import time
    from PySide6.QtCore import QTimer, Qt
    from PySide6.QtTest import QTest
    from gui.block_widgets import BlockDialog
    from gui.main_window import MainWindow

    window = MainWindow(ROOT / 'examples/input_video_complete.txt', tmp_path / 'output.txt')
    window.show()
    baseline = window.source.toPlainText()

    def select(text):
        line = find_line(window.document, text)
        item = window.editor.tree.findItems(str(line), Qt.MatchFlag.MatchExactly | Qt.MatchFlag.MatchRecursive, 0)[0]
        window.editor.tree.setCurrentItem(item)

    def add(kind, value=None, *, anchor=None, position='end', invalid_names=False):
        if anchor:
            select(anchor)
        window.editor.position.setCurrentIndex(window.editor.position.findData(position))
        errors = []

        def fill():
            dialog = app.activeModalWidget()
            try:
                assert isinstance(dialog, BlockDialog)
                if invalid_names:
                    for name in ['while', '9lives']:
                        dialog.target.setText(name)
                        assert not dialog.save_button.isEnabled()
                    dialog.reject()
                    return
                if value is not None:
                    dialog.first.setCurrentIndex(dialog.first.findData(value))
                assert dialog.save_button.isEnabled()
                QTest.mouseClick(dialog.save_button, Qt.MouseButton.LeftButton)
            except BaseException as exc:
                errors.append(exc)
                dialog.reject()

        QTimer.singleShot(0, fill)
        window.editor.add_dialog(kind)
        if errors:
            raise errors[0]

    def run():
        window.run_action.trigger()
        deadline = time.monotonic() + 15
        while window.controller.active and time.monotonic() < deadline:
            QTest.qWait(10)
        assert not window.controller.active

    def remove(text):
        select(text)
        window.editor.delete_action.trigger()
        assert window.document.source == window.source.toPlainText() == baseline

    try:
        window.speed.setCurrentIndex(0)
        add('set', invalid_names=True)
        assert window.document.source == baseline

        add('if', 'true', anchor='if arany', position='body')
        add('print', '1', anchor='if true', position='body')
        valid = window.document.source
        add('while', 'false', anchor='if true', position='body')
        assert window.document.source == valid
        assert 'Legfeljebb három' in window.game.notifications.visible[-1].text
        run()
        assert window.controller.state == 'completed' and window.controller.robot.gold == 4
        assert window.console.toPlainText().splitlines() == ['1', '1', '1', '1', '4']
        remove('if true')

        add('mine')
        run()
        assert window.controller.state == 'error'
        assert 'E_NO_GOLD' in window.game.notifications.visible[-1].text
        assert window.output_path.read_bytes().endswith(b'14 mine here E_NO_GOLD\nEOR\n')
        window.editor.tree.setCurrentItem(window.editor.tree.topLevelItem(window.editor.tree.topLevelItemCount() - 1))
        window.editor.delete_action.trigger()
        assert window.document.source == baseline

        add('while', 'true')
        add('print', '1', anchor='while true', position='body')
        run()
        log = window.output_path.read_bytes().splitlines()
        assert window.controller.state == 'limit' and window.controller.engine.count == 1000
        assert len(log) == 1001 and log[-1] == b'INSTRUCTION_COUNT_LIMIT_EXCEEDED'
        assert b'EOR' not in log
        assert 'INSTRUCTION_COUNT_LIMIT_EXCEEDED' in window.game.notifications.visible[-1].text
        remove('while true')
        run()
        assert window.controller.state == 'completed' and window.console.toPlainText() == '4'
        assert window.controller.engine.count == 64
    finally:
        window.saved_source = window.source.toPlainText()
        window.close()
