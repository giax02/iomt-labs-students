"""Constants of the tutorial fork (MotionSense): paths, sampling, labels, subjects, energy."""

from __future__ import annotations

import os
from pathlib import Path


# --- paths -------------------------------------------------------------------
def _find_root() -> Path:
    """Repository root: $IOMTLAB_ROOT, else the first parent (of the working directory, then of the
    package) holding pyproject.toml and src/iomtlab, else the working directory."""
    env = os.environ.get("IOMTLAB_ROOT")
    if env:
        return Path(env).expanduser().resolve()
    for start in (Path.cwd(), Path(__file__).resolve().parent):
        for d in (start, *start.parents):
            if (d / "pyproject.toml").is_file() and (d / "src" / "iomtlab").is_dir():
                return d
    return Path.cwd()


REPO_ROOT = _find_root()
#: UAV-FD dataset folder; $IOMTLAB_DATA_DIR overrides it.
DATA_DIR = Path(os.environ.get("IOMTLAB_DATA_DIR", REPO_ROOT / "dataset"))

TUG_RESULTS_DIR = Path(os.environ.get("IOMTLAB_TUG_DIR",
                                      REPO_ROOT / "data" / "tug-results"))

# --- signal pipeline --------------------------------------------------------
TARGET_HZ = 350.0
WINDOW_SIZE = 350  # 1 s
WINDOW_SHIFT = 350  # 0 % overlap

SENSOR_CHANNELS = ["x_acc", "y_acc", "z_acc", "x_gyro", "y_gyro", "z_gyro"]
N_CHANNELS = len(SENSOR_CHANNELS)

# Full scale per device [m/s², rad/s], from the sensor datasheets: int16 samples of Lab 1, the "full scale"
# input of Lab 4. In a project FULL_SCALE = None is enough (scaling="standard" needs no full scale).
FULL_SCALE = None
#{
#    "iphone": {"acc": 8 * 9.80665, "gyro": 2000 * 3.141592653589793 / 180},   # assumption: ±8 g, ±2000 °/s
#}

# --- labels -----------------------------------------------------------------
LABEL_NAMES = ["NO_FAULT", "FAULT_5", "FAULT_10"]
LABEL_MAP = {name: i for i, name in enumerate(LABEL_NAMES)}
N_CLASSES = len(LABEL_NAMES)

# Short, under-represented classes: most mixed windows contain one of them.
TRANSIENT_LABELS = []   # one activity per trial

# --- subjects ---------------------------------------------------------------
# --- subjects ---------------------------------------------------------------
ALL_SUBJECTS = (
    [f"NO_FAULT{k}" for k in range(1, 7)]
    + [f"FAULT_M{k}_5" for k in range(1, 7)]
    + [f"FAULT_M{k}_10" for k in range(1, 7)]
)

SUBJECT_ORIENTATIONS = {}

# --- dataset description ----------------------------------------------------
# spec._tug() builds the active DatasetSpec from the constants above and below.
# A fork on another dataset changes them here only.
# --- dataset description ----------------------------------------------------
DATASET_NAME = "uav_fd"
DATASET_SOURCE = (
    "Baldini A. et al., ICUAS 2023, doi:10.1109/ICUAS57906.2023.10156060; "
    "Zenodo 10.5281/zenodo.7648996, CC BY 4.0"
)
DEVICE = "pixhawk"
CHANNEL_SCALE = ["acc", "acc", "acc", "gyro", "gyro", "gyro"]
CHANNEL_UNITS = ["m/s²", "m/s²", "m/s²", "rad/s", "rad/s", "rad/s"]
CHANNEL_SHORT = ["ax", "ay", "az", "gx", "gy", "gz"]
SAMPLE_BITS = 16
TRIADS = [(0, 1, 2), (3, 4, 5)]
TRIAD_NAMES = ["a", "w"]
CLASS_SHORT = ["no fault", "5%", "10%"]
SPECTRAL_BANDS = [
    (0, 5), (5, 10), (10, 15), (15, 20), (20, 25),
    (25, 30), (30, 35), (35, 40), (40, 45), (45, 50),
    (50, 55), (55, 60), (60, 65), (65, 70), (70, 75),
    (75, 80), (80, 85), (85, 90), (90, 95), (95, 100),
    (100, 105), (105, 110), (110, 115), (115, 120), (120, 125),
    (125, 130), (130, 135), (135, 140), (140, 145), (145, 150),
    (150, 155), (155, 160), (160, 165), (165, 170), (170, 175),
] # 5 Hz bands as in Pose et al. 2025

# --- where every value of the dataset comes from ------------------------------
# One entry per constant: its source, or "assumption: ..." and where it is checked (check_fork).
CONFIG_SOURCES = {
    "TARGET_HZ": "Baldini et al., ICUAS 2023 & Guide_UAV-FD §1: custom ArduPilot IMU log at 350 Hz",
    "WINDOW_SIZE": "assumption: 1 s = 350 samples (~100 rotor revolutions at ~100 Hz), Guide_UAV-FD §4 & §6; checked in step 3",
    "WINDOW_SHIFT": "assumption: 0% overlap (1 decision per second), as assumed in Guide_UAV-FD §4",
    "SENSOR_CHANNELS": "ArduPilot IMU messages (cols 7-9 acc, cols 4-6 gyro), Guide_UAV-FD §2; mean of IMU_0..2 (or single IMU, verify in step 2)",
    "FULL_SCALE": "None: scaling='standard' used in every run as requested in Guide_UAV-FD §7; ranges checked in step 3",
    "CHANNEL_SCALE": "acc for the three acceleration axes, gyro for the three angular rate axes",
    "CHANNEL_UNITS": "assumption: m/s² for acceleration and rad/s for angular rate (ArduPilot IMU log); check magnitudes in step 3",
    "SAMPLE_BITS": "16-bit raw sample on the node, as assumed in Guide_UAV-FD §4 (1 s, 1 IMU = 4.1 KiB)",
    "TRIADS": "accelerometer (0,1,2) and gyroscope (3,4,5), three axes each",
    "LABEL_NAMES": "three damage levels: intact, 5% chipped, 10% chipped (Guide_UAV-FD §2-3)",
    "ALL_SUBJECTS": "18 flights (NO_FAULT1..6, FAULT_M1..6_5, FAULT_M1..6_10), Guide_UAV-FD §2",
    "SPECTRAL_BANDS": "all below 175 Hz = TARGET_HZ/2; band (80, 120) Hz covers the ~100 Hz rotor rotation peak (Guide_UAV-FD §1, Fig. 1, §6)",
    "DATASET_SOURCE": "Baldini A. et al., ICUAS 2023, doi:10.1109/ICUAS57906.2023.10156060; Zenodo 7648996 (CC BY 4.0)",
}
# --- energy and channel constants -----------------------------------------
# Block 5.1. e_mac_J = kappa * f^2 * gamma, values of QPART Table II (arXiv:2506.23934).
ENERGY = {
    "e_mac_J": 0.6e-9,        # per MAC on the node
    "e_bit_lowpower_J": 240e-9,   # 60 mW at 250 kbit/s, IEEE 802.15.4
    "e_bit_mobile_J": 70e-9,      # 700 mW at 10 Mbit/s, cellular
    "rate_lowpower_bps": 250e3,
    "rate_mobile_bps": 10e6,
    "usable_fraction": 0.60,      # usable share of the channel
}
