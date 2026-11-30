"""A design.md színei és a helyi, natív Qt-val betölthető betűkészlet."""
from dataclasses import dataclass
import colorsys
from pathlib import Path
import re

from PySide6.QtGui import QColor, QFontDatabase

ASSETS = Path(__file__).parent / 'assets'
_fonts_loaded = False


def load_fonts() -> None:
    global _fonts_loaded
    if not _fonts_loaded:
        font_id = QFontDatabase.addApplicationFont(str(ASSETS / 'fonts/Montserrat.ttf'))
        if font_id < 0:
            raise RuntimeError('A mellékelt Montserrat betűkészlet nem tölthető be.')
        _fonts_loaded = True


def luminance(color: QColor) -> float:
    def linear(value):
        return value / 12.92 if value <= .04045 else ((value + .055) / 1.055) ** 2.4
    return sum(linear(c) * weight for c, weight in zip(color.getRgbF()[:3], (.2126, .7152, .0722)))


def contrast(first: QColor, second: QColor) -> float:
    light, dark = sorted((luminance(first), luminance(second)), reverse=True)
    return (light + .05) / (dark + .05)


def readable_color(raw: str, ratio: float) -> str:
    color = QColor(raw)
    surface = QColor('#141414')
    if contrast(color, surface) >= ratio:
        return color.name()
    hue, lightness, saturation = colorsys.rgb_to_hls(*color.getRgbF()[:3])
    low, high = lightness, 1.0
    for _ in range(24):
        middle = (low + high) / 2
        candidate = QColor.fromRgbF(*colorsys.hls_to_rgb(hue, middle, saturation))
        if contrast(candidate, surface) < ratio:
            low = middle
        else:
            high = middle
    return QColor.fromRgbF(*colorsys.hls_to_rgb(hue, min(1, high + .002), saturation)).name()


@dataclass(frozen=True)
class Theme:
    raw: str = '#ffffff'

    def __post_init__(self):
        if not isinstance(self.raw, str) or not re.fullmatch(r'#[0-9a-fA-F]{6}', self.raw):
            object.__setattr__(self, 'raw', '#ffffff')
        else:
            object.__setattr__(self, 'raw', self.raw.lower())

    @property
    def accent(self) -> str:
        return readable_color(self.raw, 3.0)

    @property
    def text(self) -> str:
        return readable_color(self.raw, 4.5)

    @property
    def inverse(self) -> str:
        fill = QColor(self.accent)
        return max(('#000000', '#ffffff'), key=lambda c: contrast(QColor(c), fill))

    def color(self, opacity: float = 1) -> QColor:
        color = QColor(self.text)
        color.setAlphaF(opacity)
        return color

    def rgba(self, opacity: float) -> str:
        color = QColor(self.text)
        return f'rgba({color.red()}, {color.green()}, {color.blue()}, {round(opacity * 255)})'

    def stylesheet(self, scale: float = 1.) -> str:
        values = {'ACCENT': self.accent, 'INK': self.text, 'INVERSE': self.inverse,
                  'MUTED': self.rgba(.68), 'FAINT': self.rgba(.48), 'DISABLED': self.rgba(.28),
                  'LINE': self.rgba(.24), 'RULE': self.rgba(.28),
                  'HOVER': self.rgba(.08), 'PRESS': self.rgba(.16)}
        text = (Path(__file__).parent / 'styles.qss').read_text(encoding='utf-8')
        for name, value in values.items():
            text = text.replace('@' + name + '@', value)
        if scale != 1:
            text = re.sub(r'(-?\d+(?:\.\d+)?)px',
                          lambda match: f'{round(float(match[1]) * scale)}px', text)
        return text

    def help_css(self) -> str:
        return f'''
            body {{ color: {self.text}; font-family: Montserrat; }}
            h2 {{ font-size: 24px; font-weight: 800; color: {self.text}; }}
            h3 {{ font-size: 16px; font-weight: 700; }}
            p {{ line-height: 145%; }}
            a {{ color: {self.text}; text-decoration: underline; }}
            code, pre {{ font-family: Consolas; color: #ffffff; }}
            pre {{ background-color: #202020; white-space: pre-wrap; }}
            td {{ padding: 7px; }}
        '''
