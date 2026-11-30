from dataclasses import dataclass


FATAL_MINING_ERRORS = frozenset({'E_NO_ENERGY', 'E_COLLAPSE'})


MESSAGES: dict[str, str] = {
    'E_NOT_LIST': 'A művelet listát vár.',
    'E_LIST_INDEX': 'A listaindex nem egész szám, vagy a lista határain kívül esik (0-tól indexelünk).',
    'E_LIST_TYPE': 'A lista azonos típusú számokat vagy logikai értékeket tárolhat; beágyazott lista nincs.',
    'E_MINING_DISABLED': 'Ez a művelet csak a II. fordulós bányászati módban használható.',
    'E_NOT_DRILLABLE': 'A robot előtt nincs fúrható kőzet.',
    'E_NO_ENERGY': 'Az akkumulátor lemerült; a futás hibával leállt.',
    'E_NOT_CHARGER': 'Tölteni csak a robot kiinduló mezőjén lehet.',
    'E_ALREADY_SUPPORTED': 'Ezen a mezőn már van támasz.',
    'E_COLLAPSE': 'A bánya beomlott, a robot megsemmisült; a futás hibával leállt.',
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
