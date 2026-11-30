import pytest
from core.errors import RuntimeFault
from core.maze import parse_input
from core.robot import Robot


@pytest.mark.parametrize(('symbol', 'direction'), [('^', 0), ('<', 1), ('v', 2), ('>', 3)])
def test_directions_and_four_turns(symbol, direction):
    robot = Robot(parse_input(f'1 3\n{symbol}@#\n').maze)
    assert robot.direction == direction
    robot.turn_by(1)
    assert robot.direction == (direction + 1) % 4
    robot.turn_by(3)
    assert robot.direction == direction
    robot.turn_by(100)
    assert robot.direction == direction


def test_intermediate_cells_gold_reset_and_edge():
    maze = parse_input('1 5\n>.@.#\n').maze
    robot = Robot(maze)
    assert robot.discovered == {(0, 0)}
    assert robot.sensor == 0
    assert robot.discovered == {(0, 0)}
    assert robot.is_there(2) is False
    assert robot.discovered == {(0, 0), (0, 1)}
    robot.step_forward(2)
    assert robot.cells[0][2] == '@' and robot.gold == 0
    robot.mine_here()
    assert robot.gold == 1 and robot.cells[0][2] == '.'
    with pytest.raises(RuntimeFault, match='E_NO_GOLD'):
        robot.mine_here()
    with pytest.raises(RuntimeFault, match='E_BEDROCK_HIT'):
        robot.step_forward(2)
    assert robot.col == 3
    assert robot.discovered == {(0, 0), (0, 1), (0, 2), (0, 3)}
    assert robot.is_there(1)
    assert (0, 4) in robot.discovered
    robot.reset()
    assert robot.col == 0 and robot.gold == 0 and robot.cells[0][2] == '@'
    assert robot.discovered == {(0, 0)} and maze.cells[0][2] == '@'


def test_outside_wall_never_discovered():
    robot = Robot(parse_input('1 1\n^\n').maze)
    assert robot.sensor == 1 and robot.is_there(1)
    assert not robot.is_there(0) and not robot.is_there(2)
    assert robot.discovered == {(0, 0)}
    with pytest.raises(RuntimeFault):
        robot.step_forward(1)
    robot.step_forward(0)


def test_map_roundtrip_and_program():
    source = '2 4\n>.@#\n.#..\nprint 1\n'
    assert parse_input(source).to_text() == source
    assert parse_input('\ufeff' + source).to_text() == source


@pytest.mark.parametrize('method', ['step_forward', 'turn_by', 'is_there'])
@pytest.mark.parametrize('value', [True, False, -1])
def test_bad_robot_args(method, value):
    robot = Robot(parse_input('1 1\n>\n').maze)
    with pytest.raises(RuntimeFault, match='E_BAD_ARG'):
        getattr(robot, method)(value)
