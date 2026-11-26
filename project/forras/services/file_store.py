"""A bemenet mentése: csak teljes kiírás után cseréljük le az előző fájlt."""
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


def save_text(path: str | Path, text: str) -> None:
    target = Path(path).resolve()
    temporary = None
    try:
        with NamedTemporaryFile(mode='w', encoding='utf-8', newline='\n',
                                dir=target.parent, prefix=f'.{target.name}.',
                                suffix='.tmp', delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, target)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()
