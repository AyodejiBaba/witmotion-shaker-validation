# WitMotion Shaker Vibration Validation

## Overview
This project measures vibration input from a shaker using a WitMotion WT901C sensor and validates signal quality for energy harvesting experiments.

## Key Results
- Noise floor: ~0.001 g
- 50 Hz vibration: ~0.02 g
- Signal-to-noise ratio: ~16×

## Hardware Setup
- WitMotion WT901C (RS485)
- Waveshare USB–RS485 adapter
- External 5V power
- Shaker system

## Software
- Python (pyserial)
- Custom decoder for WitMotion protocol

## Example Output
Ax=0.02 g | Ay=0.01 g | Az=1.00 g


## Data
See `/data` folder for raw logs.

## Docs
See `/docs` for experiment details.

## Key Findings

- Sensor noise floor ≈ 0.001 g
- 50 Hz excitation produces ≈ 0.02 g vibration
- Signal clearly distinguishable from noise
- Measurement setup validated for further experiments