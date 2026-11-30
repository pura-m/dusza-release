"""A szervezői válaszokon alapuló bányaszabályok és menthető energiaköltségek."""
from dataclasses import asdict, dataclass
import json


BLOCKED_TILES = frozenset('#rg')
DRILLABLE_TILES = frozenset('rg')
TILE_NAMES = {'.': 'Üres kamra', '@': 'Arany', '#': 'Átfúrhatatlan kőzet',
              'r': 'Fúrható kőzet', 'g': 'Aranytartalmú fúrható kőzet'}
SCAN_CODES = {'.': 0, '#': 1, '@': 2, 'r': 3, 'g': 4}
COST_LABELS = {
    'step_cost': 'Előrelépés / mező',
    'turn_cost': 'Fordulás / bal negyedfordulat',
    'mine_cost': 'Arany begyűjtése (mine here)',
    'sensor_cost': 'Szenzor (isThere)',
    'drill_cost': 'Fúrás és belépés (mine.drill)',
    'support_cost': 'Támasz elhelyezése (mine.support)',
    'charge_cost': 'Töltés indítása (mine.charge)',
    'safe_cost': 'Biztonság vizsgálata (mine.safe)',
    'gold_scan_cost': 'Fal aranytartalma (mine.hasGold)',
    'scan_cost': 'Mezőtípus vizsgálata (mine.scan)',
    'energy_query_cost': 'Energia lekérdezése (mine.energy)',
    'supports_query_cost': 'Lerakott támaszok száma (mine.supports)',
    'risk_cost': 'Veszély vizsgálata (mine.risk)',
}
QUERY_COSTS = {
    'mine.energy': 'energy_query_cost', 'mine.supports': 'supports_query_cost',
    'mine.risk': 'risk_cost', 'mine.safe': 'safe_cost',
    'mine.hasGold': 'gold_scan_cost', 'mine.scan': 'scan_cost',
}


@dataclass(frozen=True)
class MiningRules:
    energy: int = 100
    step_cost: int = 1
    turn_cost: int = 1
    mine_cost: int = 3
    sensor_cost: int = 1
    drill_cost: int = 10
    support_cost: int = 5
    charge_cost: int = 0
    safe_cost: int = 1
    gold_scan_cost: int = 1
    scan_cost: int = 1
    energy_query_cost: int = 0
    supports_query_cost: int = 0
    risk_cost: int = 1

    def __post_init__(self):
        for key in self.__dataclass_fields__:
            low, high = (1, 100000) if key == 'energy' else (0, 1000)
            value = getattr(self, key)
            if type(value) is not int or not low <= value <= high:
                raise ValueError(f'Hibás bányabeállítás: {key}, megengedett tartomány: {low}–{high}.')

    def header(self) -> str:
        return '!minescript2 ' + json.dumps(asdict(self), separators=(',', ':'), sort_keys=True)

    @classmethod
    def from_header(cls, text: str):
        try:
            data = json.loads(text.removeprefix('!minescript2 '))
            if not isinstance(data, dict) or set(data) != set(cls.__dataclass_fields__):
                raise ValueError
            return cls(**data)
        except (ValueError, TypeError) as exc:
            raise ValueError('Hibás !minescript2 fejléc; az akkukapacitás és az összes műveleti költség '
                             'egész számként szükséges. A korábbi próbaszabályok nem használhatók.') from exc
