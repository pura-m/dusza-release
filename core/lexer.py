from dataclasses import dataclass
import re

from core.errors import SyntaxIssue

KEYWORDS = frozenset('and by else false forward here if isthere mine not or print set step to true turn while'.split())
BINARY_OPERATORS = frozenset(['+', '-', '*', '=', '<>', '<', '<=', '>', '>=', 'and', 'or'])


def validate_identifier(value: str, line: int = 0) -> str:
    if not re.fullmatch(r'[A-Za-z][A-Za-z0-9]*', value):
        raise SyntaxIssue('A változónév angol betűvel kezdődjön, és csak angol betűt vagy számjegyet tartalmazzon.', line)
    if value.lower() in KEYWORDS:
        raise SyntaxIssue(f'A(z) „{value}” fenntartott kulcsszó, nem lehet változónév.', line)
    return value


def validate_simple(value: str, line: int = 0) -> str:
    if value in ('true', 'false'):
        return value
    if re.fullmatch(r'[0-9]+', value):
        digits = value.lstrip('0') or '0'
        if len(digits) > 3 or int(digits) > 100:
            raise SyntaxIssue('A forráskódbeli egész szám 0 és 100 közé essen.', line)
        return value
    return validate_identifier(value, line)


@dataclass(frozen=True)
class SourceLine:
    number: int
    indent: int
    tokens: tuple[str, ...]


def tokenize(source: str) -> list[SourceLine]:
    result: list[SourceLine] = []
    for number, raw in enumerate(source.splitlines(), 1):
        if '\t' in raw:
            raise SyntaxIssue('Behúzáshoz szóközt használj, tabulátort ne.', number)
        if not raw.strip():
            raise SyntaxIssue('A programon belül nem lehet üres sor.', number)
        indent = len(raw) - len(raw.lstrip(' '))
        tokens = tuple(raw[indent:].split(' '))
        if '' in tokens:
            raise SyntaxIssue('A tokenek között pontosan egy szóköz legyen.', number)
        result.append(SourceLine(number, indent, tokens))
    return result
