from dataclasses import dataclass
from pathlib import Path
from typing import TextIO

from core.runtime import Value, value_text


@dataclass
class LogEntry:
    line: int
    api: str | None = None
    parameter: Value | None = None
    result: Value | None = None
    error: str | None = None
    details: tuple[str, ...] = ()

    def text(self) -> str:
        parts = [str(self.line)]
        if self.api is not None:
            parts.append(self.api)
        parts.extend(self.details)
        if self.parameter is not None:
            parts.append(value_text(self.parameter))
        if self.result is not None:
            parts.append(value_text(self.result))
        if self.error is not None:
            parts.append(self.error)
        return ' '.join(parts)


class RunLogger:
    def __init__(self, path: str | Path | None = None) -> None:
        self.lines: list[str] = []
        self.stream: TextIO | None = Path(path).open('w', encoding='utf-8', newline='\n') if path is not None else None
        self.closed = False

    def write(self, line: str) -> None:
        if self.closed:
            raise RuntimeError('A napló már lezárult.')
        try:
            if self.stream is not None:
                self.stream.write(line + '\n')
                self.stream.flush()
        except OSError:
            # Az eredeti írási hibát őrizzük meg akkor is, ha a lezárás is hibás.
            try:
                self.close()
            except OSError:
                pass
            raise
        self.lines.append(line)

    def close(self) -> None:
        if self.closed:
            return
        try:
            if self.stream is not None:
                self.stream.close()
        finally:
            self.closed = True

    @property
    def text(self) -> str:
        return ''.join(line + '\n' for line in self.lines)
