from copy import deepcopy
from dataclasses import asdict

import pytest

from core.errors import RuntimeFault
from core.interpreter import Interpreter
from core.logger import RunLogger
from core.maze import parse_input, read_input
from core.mining import COST_LABELS, MiningRules
from core.parser import parse
from core.robot import Robot
from gui.raycast import cast_ray


def maze(cells='>rg@#', **rules):
    rows = cells.splitlines()
    return parse_input(MiningRules(**rules).header() + f'\n{len(rows)} {len(rows[0])}\n{cells}\n').maze


def surrounding(empty_count):
    cells = [list('###'), list('>r#'), list('###')]
    others = [(0, 0), (0, 1), (0, 2), (1, 2), (2, 0), (2, 1), (2, 2)]
    for row, col in others[:empty_count - 1]:
        cells[row][col] = '.'
    return '\n'.join(''.join(row) for row in cells)


@pytest.mark.parametrize('tile,scan,gold', [('r', 3, False), ('g', 4, True)])
def test_drill_enters_one_cell_and_preserves_embedded_gold(tile, scan, gold):
    robot = Robot(maze(f'>{tile}@#'))
    assert robot.is_there(1)
    assert robot.mining_query('mine.scan') == scan
    assert robot.mining_query('mine.hasGold') is gold
    assert robot.mining_query('mine.safe')
    assert cast_ray(robot.cells, .5, .5, 1, 0).col == 1
    robot.drill()
    assert robot.col == 1 and robot.energy == 86
    assert robot.cells[0][1] == ('@' if gold else '.')
    assert cast_ray(robot.cells, .5, .5, 1, 0).col == 3
    assert robot.gold == 0
    assert robot.maze.gold_count == (2 if gold else 1)
    if gold:
        robot.mine_here()
        assert robot.gold == 1
    robot.step_forward(1)
    robot.mine_here()
    assert robot.gold == (2 if gold else 1)


@pytest.mark.parametrize('cells', ['>#', '>.', '>@', '>'])
def test_non_drillable_targets_leave_world_unchanged(cells):
    robot = Robot(maze(cells))
    before = deepcopy(robot.__dict__)
    with pytest.raises(RuntimeFault, match='E_NOT_DRILLABLE'):
        robot.drill()
    assert robot.__dict__ == before
    assert robot.mining_query('mine.safe') is False
    assert robot.mining_query('mine.risk') is False
    assert robot.mining_query('mine.hasGold') is False


@pytest.mark.parametrize('empty', range(1, 9))
def test_collapse_threshold_uses_all_eight_neighbors(empty):
    robot = Robot(maze(surrounding(empty)))
    assert robot.empty_neighbors(1, 1) == empty
    assert robot.mining_query('mine.safe') is (empty < 6)
    assert robot.mining_query('mine.risk') is (empty >= 6)
    if empty >= 6:
        with pytest.raises(RuntimeFault, match='E_COLLAPSE'):
            robot.drill()
        assert robot.destroyed and robot.last_collapse == {(1, 1)}
    else:
        robot.drill()
        assert not robot.destroyed and not robot.last_collapse
    assert (robot.row, robot.col) == (1, 1)


def test_support_removes_only_its_own_cell_from_empty_count():
    robot = Robot(maze(surrounding(6)))
    assert robot.drill_risk()
    robot.place_support()
    assert robot.empty_neighbors(1, 1) == 5
    assert not robot.drill_risk()
    robot.drill()
    assert robot.energy == 85 and not robot.destroyed
    robot = Robot(maze(surrounding(7)))
    robot.place_support()
    assert robot.empty_neighbors(1, 1) == 6
    with pytest.raises(RuntimeFault, match='E_COLLAPSE'):
        robot.drill()


def test_gold_is_not_empty_and_plain_movement_does_not_trigger_collapse():
    robot = Robot(maze(surrounding(6).replace('.', '@', 1)))
    assert robot.empty_neighbors(1, 1) == 5
    robot.drill()
    robot = Robot(maze('...\n>..\n...'))
    robot.step_forward(1)
    assert robot.empty_neighbors(1, 1) == 8
    assert not robot.destroyed


def test_boundary_is_not_empty_and_remote_support_gives_no_radius_protection():
    robot = Robot(maze('>r'))
    assert robot.empty_neighbors(0, 1) == 1
    robot.place_support()
    assert robot.empty_neighbors(0, 1) == 0
    robot.drill()
    robot = Robot(maze('>....\n#.r..\n#....'))
    robot.place_support()
    robot.step_forward(2)
    robot.turn_by(3)
    assert robot.empty_neighbors(1, 2) == 8
    assert robot.drill_risk()


def test_unlimited_supports_on_all_225_cells():
    robot = Robot(maze('\n'.join(['>' + '.' * 14] + ['.' * 15] * 14), energy=10000))
    robot.place_support()
    for row in range(15):
        for _ in range(14):
            robot.step_forward(1)
            robot.place_support()
        if row < 14:
            turn = 3 if row % 2 == 0 else 1
            robot.turn_by(turn)
            robot.step_forward(1)
            robot.turn_by(turn)
            robot.place_support()
    assert robot.mining_query('mine.supports') == 225


def test_duplicate_support_is_free_and_does_not_remove_gold():
    robot = Robot(maze('>@#'))
    robot.step_forward(1)
    robot.place_support()
    before = deepcopy(robot.__dict__)
    with pytest.raises(RuntimeFault, match='E_ALREADY_SUPPORTED'):
        robot.place_support()
    assert robot.__dict__ == before and robot.cells[0][1] == '@'
    robot.mine_here()
    assert robot.gold == 1 and robot.supports == {(0, 1)}


@pytest.mark.parametrize('energy', [9, 10])
def test_depletion_at_or_below_zero_is_terminal_before_world_change(energy):
    robot = Robot(maze('>r#', energy=energy))
    with pytest.raises(RuntimeFault, match='E_NO_ENERGY'):
        robot.drill()
    assert robot.energy == 0 and robot.depleted
    assert robot.col == 0 and robot.cells[0][1] == 'r'
    for method in (robot.charge, robot.place_support, lambda: robot.turn_by(0),
                   lambda: robot.mining_query('mine.energy')):
        with pytest.raises(RuntimeFault, match='E_NO_ENERGY'):
            method()
    robot.reset()
    assert robot.energy == energy and not robot.depleted


def test_partial_step_and_turn_stop_on_depletion_and_zero_counts_are_free():
    robot = Robot(maze('>...', energy=3))
    robot.step_forward(0)
    robot.turn_by(0)
    assert robot.energy == 3
    with pytest.raises(RuntimeFault, match='E_NO_ENERGY'):
        robot.step_forward(3)
    assert robot.col == 2 and robot.energy == 0
    robot = Robot(maze(energy=4))
    with pytest.raises(RuntimeFault, match='E_NO_ENERGY'):
        robot.turn_by(100000000000000)
    assert robot.direction == 2 and robot.energy == 0
    robot = Robot(maze(turn_cost=0))
    robot.turn_by(100000000000003)
    assert robot.direction == 2 and robot.energy == 100


@pytest.mark.parametrize('cost_name,operation', [
    ('step_cost', lambda r: r.step_forward(1)),
    ('turn_cost', lambda r: r.turn_by(1)),
    ('mine_cost', lambda r: (r.step_forward(1), r.mine_here())),
    ('sensor_cost', lambda r: r.is_there(2)),
    ('drill_cost', lambda r: (r.step_forward(1), r.drill())),
    ('support_cost', lambda r: r.place_support()),
    ('safe_cost', lambda r: r.mining_query('mine.safe')),
    ('gold_scan_cost', lambda r: r.mining_query('mine.hasGold')),
    ('scan_cost', lambda r: r.mining_query('mine.scan')),
    ('energy_query_cost', lambda r: r.mining_query('mine.energy')),
    ('supports_query_cost', lambda r: r.mining_query('mine.supports')),
    ('risk_cost', lambda r: r.mining_query('mine.risk')),
])
def test_each_robot_operation_has_independent_configurable_cost(cost_name, operation):
    costs = dict.fromkeys(COST_LABELS, 0)
    costs[cost_name] = 7
    robot = Robot(maze('>@g#', energy=15, **costs))
    operation(robot)
    assert robot.energy == 8
    robot = Robot(maze('>@g#', energy=7, **costs))
    with pytest.raises(RuntimeFault, match='E_NO_ENERGY'):
        operation(robot)
    assert robot.energy == 0 and robot.depleted


def test_charging_only_at_start_cost_is_paid_before_full_recharge():
    robot = Robot(maze('>.', energy=20, charge_cost=3))
    robot.step_forward(1)
    before = deepcopy(robot.__dict__)
    with pytest.raises(RuntimeFault, match='E_NOT_CHARGER'):
        robot.charge()
    assert robot.__dict__ == before
    robot.turn_by(2)
    robot.step_forward(1)
    assert robot.at_charger and robot.energy == 16
    robot.charge()
    assert robot.energy == 20
    robot = Robot(maze(energy=3, charge_cost=3))
    with pytest.raises(RuntimeFault, match='E_NO_ENERGY'):
        robot.charge()


def test_queries_only_spend_their_configured_energy_and_scan_discovers():
    robot = Robot(maze('>g#'))
    for name, expected in [('mine.safe', True), ('mine.hasGold', True), ('mine.risk', False)]:
        before = deepcopy(robot.__dict__)
        assert robot.mining_query(name) is expected
        before['energy'] -= 1
        assert robot.__dict__ == before
    assert robot.mining_query('mine.scan') == 4
    assert (0, 1) in robot.discovered


def test_collapse_ends_run_with_immediate_event_log_and_cannot_resume(tmp_path):
    document = read_input('examples/input_collapse.txt')
    path = tmp_path / 'output.txt'
    engine = Interpreter(parse(document.source), document.maze, RunLogger(path))
    engine.step()
    assert path.read_text() == '1 mine.safe false\n'
    engine.step()
    assert path.read_text().splitlines() == ['1 mine.safe false', '2 print false']
    engine.step()
    assert engine.reason == 'error' and engine.error.code == 'E_COLLAPSE'
    assert engine.robot.energy == 89 and engine.robot.destroyed
    assert path.read_text().splitlines()[-2:] == ['3 mine.drill collapsed=2:2 E_COLLAPSE', 'EOR']
    for method in (engine.robot.drill, engine.robot.charge, engine.robot.place_support,
                   lambda: engine.robot.turn_by(1), lambda: engine.robot.step_forward(1),
                   lambda: engine.robot.mining_query('mine.safe')):
        with pytest.raises(RuntimeFault, match='E_COLLAPSE'):
            method()
    engine.robot.reset()
    assert not engine.robot.destroyed and not engine.robot.last_collapse


def test_charge_and_energy_errors_are_logged():
    engine = Interpreter(parse('turn by 1\nmine.charge\nset e to mine.energy\n'), maze())
    engine.run()
    assert engine.logger.lines == ['1 turn by 1', '2 mine.charge 100', '3 mine.energy 100', 'EOR']
    engine = Interpreter(parse('mine.drill\nprint 1\n'), maze(energy=10))
    engine.run()
    assert engine.logger.lines == ['1 mine.drill E_NO_ENERGY', 'EOR']
    assert engine.runtime.console == []


def test_reset_reconstructs_initial_world_and_budget():
    robot = Robot(maze())
    robot.place_support()
    robot.drill()
    robot.reset()
    assert robot.cells[0][1] == 'r' and robot.energy == 100 and robot.col == 0
    assert not robot.supports and not robot.excavated and not robot.last_collapse


@pytest.mark.parametrize('source', ['mine.drill', 'mine.support', 'mine.charge', 'set n to mine.energy',
                                     'set n to mine.scan', 'set n to mine.supports', 'set n to mine.risk',
                                     'set n to mine.safe', 'set n to mine.hasGold'])
def test_mining_commands_require_explicit_mode(source):
    engine = Interpreter(parse(source), parse_input('1 1\n>\n').maze)
    engine.run()
    assert engine.error.code == 'E_MINING_DISABLED'


def test_mining_file_roundtrip_and_demo():
    document = read_input('examples/input_round2.txt')
    assert parse_input(document.to_text()) == document
    engine = Interpreter(parse(document.source), document.maze)
    engine.run()
    assert engine.reason == 'completed' and engine.robot.gold == 2
    assert engine.runtime.console == ['100', '2', '[3,4]']
    assert engine.robot.at_charger and engine.robot.energy == 100
    assert engine.runtime.variables['arany'] is True
    legacy = parse_input('1 3\n>@#\nprint 1\n')
    assert legacy.to_text() == '1 3\n>@#\nprint 1\n'


@pytest.mark.parametrize('kwargs', [{'energy': -1}, {'energy': 0}, {'energy': True},
                                   {'drill_cost': -1}, {'step_cost': 1001}, {'safe_cost': 1.5}])
def test_invalid_rules(kwargs):
    with pytest.raises(ValueError):
        MiningRules(**kwargs)


def test_all_costs_can_be_zero_and_are_saved():
    rules = MiningRules(**dict.fromkeys(COST_LABELS, 0))
    assert MiningRules.from_header(rules.header()) == rules
    assert set(asdict(rules)) == {'energy', *COST_LABELS}


def test_input_rejects_unknown_or_missing_rules_and_legacy_rocks():
    for header in ['!minescript2 {}', '!minescript2 []', '!minescript2 null', '!minescript2 {',
                   '!minescript2 {"energy":100,"supports":10,"collapse_span":3,"support_radius":1}']:
        with pytest.raises(ValueError):
            parse_input(header + '\n1 2\n>r\n')
    for tile in 'rg':
        with pytest.raises(ValueError):
            parse_input(f'1 2\n>{tile}\n')
    for tile in 'R%':
        with pytest.raises(ValueError):
            maze(f'>{tile}')


def test_pure_language_operations_do_not_use_robot_energy():
    engine = Interpreter(parse('list.new a\nlist.append a 1\nset b to list.length a\n'
                               'set c to b + 1\nprint c\n'), maze(energy=1))
    engine.run()
    assert engine.reason == 'completed' and engine.robot.energy == 1
