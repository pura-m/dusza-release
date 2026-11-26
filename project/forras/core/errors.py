from dataclasses import dataclass


MESSAGES: dict[str, str] = {
    'E_TYPE_MISMATCH': 'A változó típusa az első értékadás után nem változhat.',
    'E_UNINITIALIZED': 'A változó még nem kapott értéket.',
    'E_NON_BOOL_CONDITION': 'A feltételnek logikai értéknek kell lennie.',
    'E_BAD_OPERAND': 'A művelethez nem megfelelő típusú operandus tartozik.',
    'E_BEDROCK_HIT': 'A robot falba ütközne vagy elhagyná a térképet.',
    'E_NO_GOLD': 'Ezen a mezőn nincs bányászható arany.',
    'E_BAD_ARG': 'Az API paraméterének típusa vagy értéke érvénytelen.',
    'INSTRUCTION_COUNT_LIMIT_EXCEEDED': 'A program túllépné az 1000 feldolgozott soros korlátot.',
}


class SyntaxIssue(ValueError):
    def __init__(self, message: str, line: int = 0) -> None:
        self.line = line
        self.message = message
        super().__init__(f'{line}. sor: {message}' if line else message)


@dataclass
class RuntimeFault(Exception):
    code: str
    line: int = 0
    api: str | None = None
    parameter: int | bool | None = None
    result: int | bool | None = None

    def __str__(self) -> str:
        prefix = f'{self.line}. sor: ' if self.line else ''
        return f'{prefix}{MESSAGES[self.code]} ({self.code})'
