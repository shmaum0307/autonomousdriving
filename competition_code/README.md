# SKKU AI Autonomous Driving Competition Code

This folder is the competition-ready code layer. The original workshop files in
`../교육코드` are left untouched.

## What Is Included

- `autodrive/`: Python controller package.
- `run_autodrive.py`: command-line entry point.
- `firmware/autodrive_controller/autodrive_controller.ino`: Arduino Mega firmware.
- `config.example.json`: editable runtime thresholds and ports.
- `tests/`: hardware-free planner checks.

## Control Flow

1. The laptop reads camera frames and LiDAR scans.
2. Python detects lane position, traffic light color, crosswalk stripes, and
   obstacle distance.
3. Python sends short serial commands to Arduino:
   `D <left_speed> <right_speed> <steer_target> <duration_ms>`.
4. Arduino drives the left motor, right motor, and steering motor.
5. Arduino stops all motors automatically if commands stop arriving.

## Arduino Setup

1. Open `firmware/autodrive_controller/autodrive_controller.ino`.
2. Check the pin map near the top of the file.
3. Upload it to the Arduino Mega.
4. If steering moves in the wrong direction, change `REVERSE_STEER_MOTOR`.
5. If the steering potentiometer endpoints differ, send:
   `CAL <left_adc> <center_adc> <right_adc>`.

Default pins:

- Left drive motor: 3, 4
- Right drive motor: 5, 6
- Steering motor: 9, 10
- Steering potentiometer: A5

## Python Setup

Install packages in the existing virtual environment or a Windows Python 3.9
environment:

```bash
python -m pip install -r requirements.txt
```

Hardware-free smoke run:

```bash
python run_autodrive.py --dry-run --no-start-wait --duration 2
```

Time-trial run:

```bash
python run_autodrive.py --mode time_trial --config config.example.json
```

Obstacle and traffic-light mission:

```bash
python run_autodrive.py --mode full_mission --config config.example.json --show
```

Parking mission:

```bash
python run_autodrive.py --mode parking --parking-slot 1 --config config.example.json
```

## Competition-Day Checklist

- Update `COM7` and `COM4` if Windows assigned different ports.
- Tune `base_speed`, `max_speed`, and `steering_gain` on the real track.
- Verify steering center and endpoints before running parking.
- Keep the car stopped before the start signal; the runner waits for Enter by
  default.
- Use `--show` only while tuning. It can slow the control loop on weak laptops.
