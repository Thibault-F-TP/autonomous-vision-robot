# Autonomous Vision-Guided Mobile Robot

Embedded robotics project developed at **Télécom Paris (Institut Polytechnique de Paris)** — a differential-drive mobile robot built on Raspberry Pi capable of autonomous navigation, visual localization via ArUco markers, and real-time web telemetry.

![Software Architecture](architecture.png)

## System Architecture

The software stack runs on a Raspberry Pi and is organized into four main modules:

* **Control & Tracking Server (`src/serveur/`):** Central state machine synchronizing visual pose estimates, motor commands, and the web interface, while reporting real-time $(x, y, \alpha)$ telemetry over **HTTPS** to the evaluation server.
* **Visual Localization & Mapping:** Camera-based ArUco marker detection and triangulation pipeline computing the robot's 2D position and heading, as well as mapping landmark coordinates across the arena.
* **Closed-Loop Motor Control & Odometry:** Differential motor control using encoder tick feedback, smooth acceleration/deceleration ramps to prevent wheel slip, and non-linear polynomial calibration (`fit_avancer.py`, `fit_tourner.py`) for Cartesian `aller_a(x, y)` waypoint navigation.
* **Web Remote Control Interface:** Lightweight Python `http.server` backend paired with a JavaScript front-end for low-latency manual teleoperation (`Z/Q/S/D`) and manual/autonomous mode switching.

## Hardware & Mechanical Design

* **Compute & Sensing:** Raspberry Pi, onboard camera module, dual DC motors with optical encoders, motor driver board.
* **Chassis:** Custom two-tier compact chassis laser-cut from SVG blueprints (`plan_decoupe_6_1.svg`).

## Testing & Calibration

Dedicated standalone test scripts are provided in `tests/` to calibrate and validate each subsystem independently:
* **Odometry & Motion:** `fit_avancer.py`, `fit_tourner.py`, `test_aller_a.py`
* **Vision & Pose Estimation:** `position_orientation.py`, `cartographie.py`
* **Telemetry & Web Backend:** `test_pos.py`, `test_web.py`

## Team & Contributions

Developed by **Group 6 — Team 1** (Télécom Paris, 2025–2026):
* **Thibault Fraigneau** — Control & tracking server logic, HTTPS telemetry reporting, and inter-module state synchronization
* **Erwan Honoré** — Closed-loop motor control, encoder calibration, and autonomous trajectory execution
* **Lylou Dubyk** — Camera calibration, ArUco marker detection, and visual triangulation
* **Rafaël Ekambi** — Web control interface and HTTP request handling
* **Chloé Godart** — Raspberry Pi OS/network setup and hardware integration
