# Autonomous Driving Competition Code

This repository contains the runnable competition code for the SKKU AI
autonomous driving car.

The original workshop PDFs, rendered pages, and local virtual environment are
not included in the repository. The code to clone and run is under
`competition_code/`.

## Can I Use Arduino IDE On Mac?

Yes. You can upload the Arduino firmware from Arduino IDE on macOS if the board
is detected.

Open:

```text
competition_code/firmware/autodrive_controller/autodrive_controller.ino
```

Select Arduino Mega 2560, choose the detected serial port, then upload.

The full car run is still easier on Windows because the official competition
materials use Windows COM ports, Windows LiDAR tooling, and DirectShow camera
settings. The Python code can be adjusted for macOS ports, but Windows is the
lowest-friction environment for the provided hardware.

## Windows Setup

1. Clone the repository.

```bash
git clone https://github.com/shmaum0307/autonomousdriving.git
cd autonomousdriving/competition_code
```

2. Install Python packages.

```bash
python -m pip install -r requirements.txt
```

3. Upload Arduino firmware.

Open this file in Arduino IDE:

```text
firmware/autodrive_controller/autodrive_controller.ino
```

4. Check Windows Device Manager and update `config.example.json`.

Default values:

```json
{
  "arduino": "COM7",
  "lidar": "COM4"
}
```

5. Run a hardware-free smoke test.

```bash
python run_autodrive.py --dry-run --no-start-wait --duration 2
```

6. Run the car.

```bash
python run_autodrive.py --mode time_trial --config config.example.json
```

For obstacle, signal-light, and lane-following combined mode:

```bash
python run_autodrive.py --mode full_mission --config config.example.json --show
```

For parking:

```bash
python run_autodrive.py --mode parking --parking-slot 1 --config config.example.json
```

## Files

- `competition_code/run_autodrive.py`: main Python runner.
- `competition_code/autodrive/`: driving, vision, sensor, and planner code.
- `competition_code/firmware/autodrive_controller/`: Arduino firmware.
- `competition_code/config.example.json`: ports and tuning values.
- `competition_code/tests/`: hardware-free planner tests.
