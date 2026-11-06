"""Fejlesztői segéd: a specifikáció szövegének és ábráinak kinyerése.

Csak ehhez a segédhez szükséges a pymupdf, az alkalmazás nem használja.
"""
from pathlib import Path
import sys
import pymupdf


def main() -> None:
    target = Path('.work/specification')
    target.mkdir(parents=True, exist_ok=True)
    with pymupdf.open(sys.argv[1]) as document:
        for index, page in enumerate(document):
            (target / f'page_{index + 1:02}.txt').write_text(page.get_text(sort=True), encoding='utf-8')
            page.get_pixmap(matrix=pymupdf.Matrix(1.4, 1.4)).save(target / f'page_{index + 1:02}.png')
        print(f'{len(document)} oldal feldolgozva: {target}')


if __name__ == '__main__':
    main()
