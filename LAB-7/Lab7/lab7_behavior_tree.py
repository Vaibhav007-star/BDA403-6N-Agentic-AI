"""
Lab 7: Implementing Behavior Trees with Python for Autonomous Agents
Course: BDA403-6N Agentic AI | Class: 6BDA
Scenario: Campus Delivery Robot using py_trees

Implements:
- Task 1: Custom Condition & Action Behaviours + Selector/Sequence structure
- Task 2: Shared py_trees Blackboard (battery, parcel, obstacle, position)
- Task 3: Decorators (Inverter, Retry, OneShot) with explanatory comments
- Task 4: Tick loop (20 ticks, 0.5 s apart) + unicode_tree & tree diagram output
- Task 5: Three test scenarios (normal delivery, low battery, obstacle on path)
"""

import argparse
import os
import sys
import time
import py_trees
from py_trees.common import Access, OneShotPolicy, Status


# ---------------------------------------------------------------------------
# TASK 1 & TASK 2: Custom Condition Behaviours (using py_trees Blackboard)
# ---------------------------------------------------------------------------

class BatteryOK(py_trees.behaviour.Behaviour):
    """Condition: Checks whether the robot's battery is at or above 20%."""

    def __init__(self, name: str = "BatteryOK", threshold: int = 20):
        super().__init__(name=name)
        self.threshold = threshold
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key="battery_level", access=Access.READ)

    def update(self) -> Status:
        battery = self.blackboard.battery_level
        if battery >= self.threshold:
            self.feedback_message = f"Battery OK ({battery}%)"
            return Status.SUCCESS
        self.feedback_message = f"Battery LOW ({battery}% < {self.threshold}%)"
        return Status.FAILURE


class ParcelAvailable(py_trees.behaviour.Behaviour):
    """Condition: Checks whether there is a parcel waiting for delivery."""

    def __init__(self, name: str = "ParcelAvailable"):
        super().__init__(name=name)
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key="parcel_status", access=Access.READ)

    def update(self) -> Status:
        status = self.blackboard.parcel_status
        if status == "waiting":
            self.feedback_message = "Parcel waiting at Campus Office"
            return Status.SUCCESS
        self.feedback_message = f"No waiting parcel (status={status})"
        return Status.FAILURE


class PathClear(py_trees.behaviour.Behaviour):
    """
    Condition: Checks whether the path ahead is clear of obstacles.
    If an obstacle is detected, it simulates switching to an alternate route
    so that a wrapping Retry decorator can succeed on a subsequent attempt.
    """

    def __init__(self, name: str = "PathClear"):
        super().__init__(name=name)
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key="obstacle", access=Access.WRITE)
        self.blackboard.register_key(key="reroute_attempts", access=Access.WRITE)

    def update(self) -> Status:
        if not self.blackboard.obstacle:
            self.feedback_message = "Path is clear"
            return Status.SUCCESS

        # Obstacle present: log and attempt alternate route for the next Retry tick
        attempts = self.blackboard.reroute_attempts + 1
        self.blackboard.reroute_attempts = attempts
        if attempts >= 2:
            # Alternate route found after retrying
            self.blackboard.obstacle = False
            self.feedback_message = (
                f"Alternate route clear on attempt {attempts}!"
            )
            return Status.FAILURE  # Let Retry trigger fresh navigation next tick

        self.feedback_message = (
            f"Obstacle blocking path (attempt {attempts}), trying another route..."
        )
        return Status.FAILURE


# ---------------------------------------------------------------------------
# TASK 1 & TASK 2: Custom Action Behaviours (using py_trees Blackboard)
# ---------------------------------------------------------------------------

class GoToDock(py_trees.behaviour.Behaviour):
    """Action: Moves to the charging dock and recharges the battery."""

    def __init__(self, name: str = "GoToDock", charge_per_tick: int = 35):
        super().__init__(name=name)
        self.charge_per_tick = charge_per_tick
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key="battery_level", access=Access.WRITE)
        self.blackboard.register_key(key="robot_position", access=Access.WRITE)

    def update(self) -> Status:
        self.blackboard.robot_position = "Charging Dock"
        current = self.blackboard.battery_level
        if current < 100:
            new_level = min(100, current + self.charge_per_tick)
            self.blackboard.battery_level = new_level
            self.feedback_message = f"Charging at dock ({new_level}%)"
            if new_level < 100:
                return Status.RUNNING
        self.feedback_message = "Battery fully charged (100%)"
        return Status.SUCCESS


class PickParcel(py_trees.behaviour.Behaviour):
    """Action: Moves to Campus Office and picks up the waiting parcel."""

    def __init__(self, name: str = "PickParcel"):
        super().__init__(name=name)
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key="parcel_status", access=Access.WRITE)
        self.blackboard.register_key(key="robot_position", access=Access.WRITE)
        self.blackboard.register_key(key="travel_step", access=Access.WRITE)

    def update(self) -> Status:
        self.blackboard.robot_position = "Campus Office"
        self.blackboard.parcel_status = "in_transit"
        self.blackboard.travel_step = 0
        self.feedback_message = "Picked up parcel at Campus Office"
        return Status.SUCCESS


class MoveToDestination(py_trees.behaviour.Behaviour):
    """
    Action: Moves toward Staff Room over multiple ticks (returns RUNNING)
    and reduces the battery level on each tick.
    """

    def __init__(
        self,
        name: str = "MoveToDestination",
        total_steps: int = 3,
        battery_drain: int = 5,
    ):
        super().__init__(name=name)
        self.total_steps = total_steps
        self.battery_drain = battery_drain
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key="battery_level", access=Access.WRITE)
        self.blackboard.register_key(key="robot_position", access=Access.WRITE)
        self.blackboard.register_key(key="travel_step", access=Access.WRITE)

    def update(self) -> Status:
        step = self.blackboard.travel_step + 1
        self.blackboard.travel_step = step
        self.blackboard.battery_level = max(
            0, self.blackboard.battery_level - self.battery_drain
        )

        if step < self.total_steps:
            self.blackboard.robot_position = f"En route ({step}/{self.total_steps})"
            self.feedback_message = (
                f"Moving to Staff Room ({step}/{self.total_steps}), "
                f"battery={self.blackboard.battery_level}%"
            )
            return Status.RUNNING

        self.blackboard.robot_position = "Staff Room"
        self.feedback_message = (
            f"Arrived at Staff Room, battery={self.blackboard.battery_level}%"
        )
        return Status.SUCCESS


class DeliverParcel(py_trees.behaviour.Behaviour):
    """Action: Hands over the parcel at the Staff Room."""

    def __init__(self, name: str = "DeliverParcel"):
        super().__init__(name=name)
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key="parcel_status", access=Access.WRITE)
        self.blackboard.register_key(key="robot_position", access=Access.READ)

    def update(self) -> Status:
        self.blackboard.parcel_status = "delivered"
        self.feedback_message = f"Delivered parcel at {self.blackboard.robot_position}"
        return Status.SUCCESS


class ReturnToDock(py_trees.behaviour.Behaviour):
    """Action: Returns the robot to the Charging Dock after delivery."""

    def __init__(self, name: str = "ReturnToDock", battery_drain: int = 5):
        super().__init__(name=name)
        self.battery_drain = battery_drain
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key="robot_position", access=Access.WRITE)
        self.blackboard.register_key(key="battery_level", access=Access.WRITE)

    def update(self) -> Status:
        self.blackboard.robot_position = "Charging Dock"
        self.blackboard.battery_level = max(
            0, self.blackboard.battery_level - self.battery_drain
        )
        self.feedback_message = (
            f"Returned to Charging Dock, battery={self.blackboard.battery_level}%"
        )
        return Status.SUCCESS


# ---------------------------------------------------------------------------
# TASK 1 & TASK 3: Build the Behavior Tree with Sequence, Selector, Decorators
# ---------------------------------------------------------------------------

def create_behavior_tree() -> py_trees.trees.BehaviourTree:
    """Constructs the Campus Delivery Robot behavior tree."""

    # Root Selector (memory=False): re-evaluates battery priority every tick
    # so recharging always takes precedence if battery drops below 20%.
    root = py_trees.composites.Selector(name="CampusDeliveryRoot", memory=False)

    # Branch 1: Recharge Sequence
    recharge_seq = py_trees.composites.Sequence(name="RechargeSequence", memory=False)

    # DECORATOR 1 (Inverter):
    # BatteryOK returns SUCCESS when battery >= 20% and FAILURE when < 20%.
    # Inverter flips this logic so RechargeSequence only runs when battery is LOW,
    # avoiding the need to write a separate BatteryLow condition class.
    battery_low = py_trees.decorators.Inverter(
        name="Inverter_BatteryLow",
        child=BatteryOK(),
    )
    recharge_seq.add_children([battery_low, GoToDock()])

    # Branch 2: Delivery Sequence (memory=True remembers completed steps while moving)
    delivery_seq = py_trees.composites.Sequence(name="DeliverySequence", memory=True)

    # Navigation sub-sequence checked before/during movement
    navigate_seq = py_trees.composites.Sequence(name="NavigateSequence", memory=False)
    navigate_seq.add_children([PathClear(), MoveToDestination()])

    # DECORATOR 2 (Retry):
    # Wraps navigation (PathClear + MoveToDestination). If an obstacle blocks the
    # path (PathClear returns FAILURE), Retry catches the failure and retries up to
    # 3 times to take another route instead of aborting the whole delivery.
    retry_navigate = py_trees.decorators.Retry(
        name="Retry_OnObstacle",
        child=navigate_seq,
        num_failures=3,
    )

    # DECORATOR 3 (OneShot):
    # Wraps ReturnToDock with ON_SUCCESSFUL_COMPLETION so once the robot
    # successfully returns to the dock after delivery, it does not repeat
    # the return action on subsequent ticks.
    return_once = py_trees.decorators.OneShot(
        name="OneShot_ReturnToDock",
        child=ReturnToDock(),
        policy=OneShotPolicy.ON_SUCCESSFUL_COMPLETION,
    )

    delivery_seq.add_children([
        ParcelAvailable(),
        PickParcel(),
        retry_navigate,
        DeliverParcel(),
        return_once,
    ])

    root.add_children([recharge_seq, delivery_seq])
    return py_trees.trees.BehaviourTree(root=root)


def init_blackboard(
    battery_level: int = 80,
    parcel_status: str = "waiting",
    obstacle: bool = False,
    robot_position: str = "Charging Dock",
) -> None:
    """Initializes shared blackboard state for a scenario."""
    py_trees.blackboard.Blackboard.clear()
    client = py_trees.blackboard.Client(name="ScenarioSetup")
    for key in (
        "battery_level",
        "parcel_status",
        "obstacle",
        "robot_position",
        "travel_step",
        "reroute_attempts",
    ):
        client.register_key(key=key, access=Access.WRITE)

    client.battery_level = battery_level
    client.parcel_status = parcel_status
    client.obstacle = obstacle
    client.robot_position = robot_position
    client.travel_step = 0
    client.reroute_attempts = 0


def read_blackboard_snapshot() -> dict:
    """Reads current blackboard values for logging."""
    client = py_trees.blackboard.Client(name="SnapshotReader")
    for key in ("battery_level", "parcel_status", "obstacle", "robot_position"):
        client.register_key(key=key, access=Access.READ)
    return {
        "battery": client.battery_level,
        "parcel": client.parcel_status,
        "obstacle": client.obstacle,
        "position": client.robot_position,
    }


# ---------------------------------------------------------------------------
# TASK 4 & TASK 5: Tick Loop, Tree Visualisation, and Scenario Runner
# ---------------------------------------------------------------------------

def run_scenario(
    scenario_name: str,
    battery_level: int,
    parcel_status: str,
    obstacle: bool,
    max_ticks: int = 20,
    tick_delay: float = 0.5,
) -> str:
    """Runs a single scenario for up to max_ticks and returns formatted output."""
    init_blackboard(
        battery_level=battery_level,
        parcel_status=parcel_status,
        obstacle=obstacle,
        robot_position="Charging Dock",
    )
    tree = create_behavior_tree()

    lines = []
    header = (
        f"\n{'=' * 70}\n"
        f"SCENARIO: {scenario_name}\n"
        f"Initial State -> Battery: {battery_level}%, Parcel: {parcel_status}, "
        f"Obstacle: {obstacle}\n"
        f"{'=' * 70}"
    )
    print(header)
    lines.append(header)

    for tick in range(1, max_ticks + 1):
        tree.tick()
        snap = read_blackboard_snapshot()
        tick_header = (
            f"\n--- Tick {tick:02d} | Pos: {snap['position']} | "
            f"Battery: {snap['battery']}% | Parcel: {snap['parcel']} | "
            f"Obstacle: {snap['obstacle']} ---"
        )
        tree_str = py_trees.display.unicode_tree(
            root=tree.root, show_status=True
        )
        print(tick_header)
        print(tree_str)
        lines.append(tick_header)
        lines.append(tree_str)

        # Stop early once parcel is delivered and robot is back at dock
        if (
            snap["parcel"] == "delivered"
            and snap["position"] == "Charging Dock"
            and tick >= 6
        ):
            done_msg = f"[Completed '{scenario_name}' in {tick} ticks]"
            print(done_msg)
            lines.append(done_msg)
            break

        if tick_delay > 0:
            time.sleep(tick_delay)

    return "\n".join(lines)


def save_tree_diagram(output_dir: str) -> None:
    """Saves ASCII tree diagram (and DOT/PNG if Graphviz is installed)."""
    os.makedirs(output_dir, exist_ok=True)
    init_blackboard()
    tree = create_behavior_tree()

    ascii_path = os.path.join(output_dir, "tree_diagram.txt")
    diagram = py_trees.display.unicode_tree(root=tree.root, show_status=False)
    with open(ascii_path, "w", encoding="utf-8") as f:
        f.write("Campus Delivery Robot - Behavior Tree Diagram\n")
        f.write("=" * 48 + "\n\n")
        f.write(diagram)
    print(f"Saved ASCII tree diagram to: {ascii_path}")

    try:
        py_trees.display.render_dot_tree(
            tree.root,
            name="tree_diagram",
            target_directory=output_dir,
        )
        print(f"Saved Graphviz tree diagram to: {output_dir}")
    except Exception as exc:
        print(f"Graphviz render skipped (optional): {exc}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Lab 7: Campus Delivery Robot Behavior Tree"
    )
    parser.add_argument(
        "--scenario",
        choices=["all", "normal", "low_battery", "obstacle"],
        default="all",
        help="Which scenario to run (default: all)",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=0.5,
        help="Delay in seconds between ticks (default: 0.5)",
    )
    parser.add_argument(
        "--ticks",
        type=int,
        default=20,
        help="Maximum ticks per scenario (default: 20)",
    )
    parser.add_argument(
        "--save-outputs",
        action="store_true",
        help="Save scenario outputs and tree diagram into screenshots/",
    )
    args = parser.parse_args()

    # Ensure UTF-8 output on Windows consoles for unicode_tree symbols
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    base_dir = os.path.dirname(os.path.abspath(__file__))
    screenshots_dir = os.path.join(base_dir, "screenshots")

    if args.save_outputs:
        save_tree_diagram(screenshots_dir)

    scenarios = {
        "normal": ("Case A: Normal Delivery", 80, "waiting", False),
        "low_battery": ("Case B: Low Battery at Start", 15, "waiting", False),
        "obstacle": ("Case C: Obstacle on the Path", 80, "waiting", True),
    }

    selected = (
        list(scenarios.keys()) if args.scenario == "all" else [args.scenario]
    )

    for key in selected:
        name, battery, parcel, obstacle = scenarios[key]
        output = run_scenario(
            scenario_name=name,
            battery_level=battery,
            parcel_status=parcel,
            obstacle=obstacle,
            max_ticks=args.ticks,
            tick_delay=args.delay,
        )
        if args.save_outputs:
            os.makedirs(screenshots_dir, exist_ok=True)
            out_file = os.path.join(screenshots_dir, f"scenario_{key}.txt")
            with open(out_file, "w", encoding="utf-8") as f:
                f.write(output + "\n")
            print(f"Saved scenario output to: {out_file}")


if __name__ == "__main__":
    main()
