from pathlib import Path

from core.interpreter import Interpreter
from core.logger import RunLogger
from core.maze import read_input
from core.parser import parse


def run_quiet(input_path: str | Path, output_path: str | Path) -> Interpreter:
    if Path(input_path).resolve() == Path(output_path).resolve():
        raise ValueError('A bemeneti és kimeneti fájl nem lehet ugyanaz.')
    document = read_input(input_path)
    program = parse(document.source)
    logger = RunLogger(output_path)
    try:
        interpreter = Interpreter(program, document.maze, logger)
        interpreter.run()
        return interpreter
    finally:
        logger.close()
