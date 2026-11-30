from pathlib import Path

from PySide6.QtCore import QObject, QTimer, Signal

from core.ast_nodes import Program
from core.errors import FATAL_MINING_ERRORS, MESSAGES, RuntimeFault
from core.interpreter import Interpreter
from core.logger import RunLogger
from core.maze import Maze
from core.robot import Robot


class ExecutionController(QObject):
    changed = Signal()
    message = Signal(str)
    fatal_error = Signal(str)

    def __init__(self, maze: Maze, output_path: Path, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self.maze = maze
        self.output_path = output_path
        self.robot = Robot(maze)
        self.engine: Interpreter | None = None
        self.state = 'ready'
        self.timer = QTimer(self)
        self.timer.setInterval(200)
        self.timer.timeout.connect(self.advance)

    @property
    def active(self) -> bool:
        return self.engine is not None and not self.engine.done

    def start(self, program: Program, debug: bool = False) -> None:
        self.stop()
        try:
            logger = RunLogger(self.output_path)
            engine = Interpreter(program, self.maze, logger)
        except OSError:
            self.state = 'error'
            self.changed.emit()
            raise
        self.engine = engine
        self.robot = self.engine.robot
        self.state = 'debug' if debug else 'running'
        if self.engine.done:
            self.state = self.engine.reason
        elif not debug:
            self.timer.start()
        self.changed.emit()

    def advance(self) -> None:
        if not self.active:
            return
        assert self.engine is not None
        try:
            self.engine.step()
        except OSError as exc:
            self.log_failed(exc)
            if self.engine.error and self.engine.error.code in FATAL_MINING_ERRORS:
                self.fatal_error.emit(f'{self.engine.error}\nNaplóhiba: {exc}')
            return
        if self.engine.done:
            self.timer.stop()
            self.state = self.engine.reason or 'error'
            if self.engine.error is not None:
                self.message.emit(str(self.engine.error))
            elif self.engine.reason == 'limit':
                self.message.emit(MESSAGES['INSTRUCTION_COUNT_LIMIT_EXCEEDED'] + ' (INSTRUCTION_COUNT_LIMIT_EXCEEDED)')
        self.changed.emit()
        if self.engine.error and self.engine.error.code in FATAL_MINING_ERRORS:
            self.fatal_error.emit(str(self.engine.error))

    def log_failed(self, error: OSError) -> None:
        self.timer.stop()
        assert self.engine is not None
        self.engine.done = True
        self.engine.reason = self.state = 'error'
        try:
            self.engine.logger.close()
        except OSError:
            pass
        self.message.emit(f'A naplófájl írása vagy lezárása sikertelen; a futás leállt: {error}')
        self.changed.emit()

    def pause(self) -> None:
        if self.active:
            if self.state == 'running':
                self.timer.stop()
                self.state = 'paused'
            else:
                self.state = 'running'
                self.timer.start()
            self.changed.emit()

    def stop(self) -> None:
        self.timer.stop()
        if self.active:
            assert self.engine is not None
            try:
                self.engine.stop()
            except OSError as exc:
                self.log_failed(exc)
            else:
                self.state = 'stopped'
                self.changed.emit()

    def reset(self) -> None:
        self.stop()
        self.engine = None
        self.robot = Robot(self.maze)
        self.state = 'ready'
        self.changed.emit()

    def manual(self, action: str) -> None:
        self.stop()
        self.state = 'manual'
        fatal_message = None
        try:
            if action == 'forward':
                self.robot.step_forward(1)
            elif action == 'left':
                self.robot.turn_by(1)
            elif action == 'right':
                self.robot.turn_by(3)
            elif action == 'mine':
                self.robot.mine_here()
            elif action == 'drill':
                self.robot.drill()
            elif action == 'support':
                self.robot.place_support()
            elif action == 'charge':
                self.robot.charge()
        except RuntimeFault as exc:
            if exc.code in FATAL_MINING_ERRORS:
                self.state = 'error'
                fatal_message = str(exc)
            if exc.code == 'E_BEDROCK_HIT':
                self.message.emit('A robot megállt a fal előtt.')
            else:
                self.message.emit(MESSAGES[exc.code])
        self.changed.emit()
        if fatal_message is not None:
            self.fatal_error.emit(fatal_message)
