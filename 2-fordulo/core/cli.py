"""Közös, magyar nyelvű parancssori súgó és paraméterhiba."""
import argparse
import sys


class HungarianFormatter(argparse.HelpFormatter):
    def add_usage(self, usage, actions, groups, prefix=None) -> None:
        super().add_usage(usage, actions, groups, prefix or 'Használat: ')


class HungarianParser(argparse.ArgumentParser):
    def __init__(self, *args, **kwargs) -> None:
        kwargs.setdefault('formatter_class', HungarianFormatter)
        kwargs['add_help'] = False
        super().__init__(*args, **kwargs)
        self._positionals.title = 'Bemenetek'
        self._optionals.title = 'Kapcsolók'
        self.add_argument('-h', '--help', action='help', help='Súgó megjelenítése és kilépés.')

    def error(self, message: str) -> None:
        self.print_usage(sys.stderr)
        self.exit(2, 'Hibás vagy hiányzó paraméter. A kapcsolókat és a fájlneveket a fenti használat szerint add meg. Részletes súgó: --help\n')
