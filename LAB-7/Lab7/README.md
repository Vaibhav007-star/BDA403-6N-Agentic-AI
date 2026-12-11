# Lab 7: Implementing Behavior Trees with Python for Autonomous Agents

**Course:** BDA403-6N Agentic AI | **Class:** 6BDA  
**Scenario:** Campus Delivery Robot (`py_trees`)

---

## 1. Setup & How to Run

```bash
pip install py_trees
python lab7_behavior_tree.py --save-outputs
```

Optional flags:
- `--scenario {all,normal,low_battery,obstacle}` — run a specific test case
- `--delay 0.5` — seconds between ticks (default: `0.5`)
- `--ticks 20` — maximum ticks per scenario (default: `20`)

---

## 2. Behavior Tree Design

```text
[o] CampusDeliveryRoot
    [-] RechargeSequence
        -^- Inverter_BatteryLow
            --> BatteryOK
        --> GoToDock
    {-} DeliverySequence
        --> ParcelAvailable
        --> PickParcel
        -^- Retry_OnObstacle
            [-] NavigateSequence
                --> PathClear
                --> MoveToDestination
        --> DeliverParcel
        -^- OneShot_ReturnToDock
            --> ReturnToDock
```

### Key Components
- **Root Selector (`CampusDeliveryRoot`, `memory=False`):** Evaluates battery priority on every tick so recharging preempts delivery if battery drops below 20%.
- **Shared Blackboard (`py_trees.blackboard`):** Stores `battery_level`, `parcel_status`, `obstacle`, and `robot_position` without global variables.
- **Decorators Used:**
  1. **`Inverter` (`Inverter_BatteryLow`):** Flips `BatteryOK` (`FAILURE` when `< 20%`) into `SUCCESS` to trigger `RechargeSequence`.
  2. **`Retry` (`Retry_OnObstacle`, `num_failures=3`):** Catches `PathClear` failures when an obstacle blocks the path and retries navigation along an alternate route.
  3. **`OneShot` (`OneShot_ReturnToDock`):** Ensures `ReturnToDock` executes only once per completed delivery.

---

## 3. Scenario Results

| Scenario | Initial State | Outcome | Saved Output |
| :--- | :--- | :--- | :--- |
| **Case A: Normal Delivery** | Battery `80%`, Parcel `waiting`, Obstacle `False` | Completed in 6 ticks (`Battery: 60%` at dock) | `screenshots/scenario_normal.txt` |
| **Case B: Low Battery** | Battery `15%`, Parcel `waiting`, Obstacle `False` | Recharged first (`15% -> 50%`), then completed delivery in 6 ticks | `screenshots/scenario_low_battery.txt` |
| **Case C: Obstacle on Path** | Battery `80%`, Parcel `waiting`, Obstacle `True` | Retried twice on obstacle, rerouted, and completed delivery in 6 ticks | `screenshots/scenario_obstacle.txt` |

Tree diagram files saved in `screenshots/`:
- `screenshots/tree_diagram.txt` (ASCII/Unicode tree)
- `screenshots/tree_diagram.dot` (Graphviz DOT source)

---

## 4. Scenario Analysis & BT vs. FSM Comparison

In **Case A (Normal Delivery)**, `BatteryOK` succeeded (80%), so the root `Selector` skipped `RechargeSequence` and entered `DeliverySequence`. The robot picked up the parcel, moved to the Staff Room across three ticks while draining 5% battery per tick, delivered the parcel, and returned to the dock once via `OneShot`. In **Case B (Low Battery)**, `BatteryOK` failed at 15%, `Inverter` flipped it to `SUCCESS`, and `GoToDock` preempted delivery to recharge the robot to 50% before `DeliverySequence` resumed and completed the job. In **Case C (Obstacle)**, `PathClear` failed when an obstacle blocked the corridor, and `Retry` caught the failure and re-attempted navigation along an alternate route until the path cleared and delivery succeeded.

A behavior tree is easier to extend than a finite state machine (FSM) for this robot because behaviours are modular and decoupled. Adding a new priority (such as emergency stop or multi-parcel pickup) only requires inserting a branch into the `Selector` or `Sequence`, whereas an FSM requires manually adding new transitions across every existing state, causing state-transition explosion.
