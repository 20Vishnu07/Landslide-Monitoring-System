# Hybrid Satellite and IoT Landslide Monitoring

A prototype exploring how broad-area terrain context and local ground observations could support landslide monitoring. This repository contains a small, runnable Python risk-score simulator; it is not a deployed early-warning system.

> **Safety and implementation status:** The project team reports using Arduino IDE and ESP32. However, this checkout contains no Arduino sketch or ESP32 firmware source, and no hardware validation evidence. It also contains no satellite processing, sensor integration, cloud upload, or alerting implementation. Do not use the simulator for evacuation, public-safety, engineering, or land-use decisions.

## Project presentation

The presentation describes the intended hybrid satellite + IoT design, including proposed Sentinel-1/2, DEM and rainfall context; ESP32 sensor nodes; data fusion; risk categories; online alerts; and offline fallback concepts. These are design proposals, not capabilities demonstrated by the code in this repository.

- [Landslide Monitoring System presentation](Landslide_Monitoring_System_v6.pptx)

## What is implemented

- A dependency-free Python command-line simulator that loads local JSON input.
- A transparent five-factor weighted sum and four deterministic score bands.
- Strict input validation: all factors must be present, finite numeric values from 0 to 1; invalid or missing values return an error rather than a score.
- A labeled synthetic example and unit/CLI tests.

There is no firmware, hardware integration, satellite processing, cloud service, database, SMS, siren control, or live warning behavior in this checkout. The project name and presentation describe the broader concept; they are not evidence of a deployed system.

## Technology stack

| Area | Verified status |
|---|---|
| Implemented simulator | Python 3.10+ and Python standard library; no third-party packages |
| Input | Local JSON file with already-normalized factor values |
| Tests | Python `unittest` |
| Hardware tools | The project team reports Arduino IDE and ESP32 use; neither firmware source nor an Arduino build configuration is present here |
| Other integrations | Satellite processing, ESP-NOW, ThingSpeak, Twilio, GSM, and offline alarm/logging are described in the presentation but are not implemented in this checkout |

## Architecture and implementation boundary

```mermaid
flowchart LR
    S1[Proposed Sentinel-1 InSAR] -.-> P[Proposed satellite processing]
    S2[Proposed Sentinel-2 NDVI] -.-> P
    D[Proposed DEM slope] -.-> P
    R[Proposed rainfall data] -.-> F
    N[Proposed ESP32 sensor nodes<br/>moisture / tilt / weather] -.-> C[Proposed central ESP32]
    P -. proposed context .-> F[Proposed data fusion]
    C -. proposed sensor data .-> F
    F -. proposed .-> T[Proposed ThingSpeak upload]
    T -. proposed .-> A[Proposed Twilio alert]
    C -. offline concept .-> L[Proposed local log / alarm / GSM]
    J[Local normalized JSON<br/>synthetic demo] --> M[Implemented Python<br/>weighted-score simulator]
    M --> O[Console score and band<br/>not an alert]
```

Solid arrows show the implemented JSON-to-score flow. Dashed arrows show the presentation's proposed satellite, ESP32, data-fusion, cloud, alert, and offline-warning concepts. The two paths are not connected in this repository. No Arduino code or hardware workflow can be built or uploaded from this checkout.

The presentation names capacitive soil-moisture sensing, MPU6050 tilt/vibration, and DHT22 temperature/humidity for proposed ESP32 nodes using ESP-NOW. None of these components is connected to the Python simulator. The simulator does not convert raw sensor readings into risk factors; for example, MPU6050 readings are not an implemented deformation measurement.

## Data flow and source map

The implemented path is:

1. `python -m landslide_monitoring` reads the bundled synthetic scenario; `--input` can select another local JSON file.
2. `landslide_monitoring\__main__.py` checks the JSON structure and delegates factor validation.
3. `landslide_monitoring\risk.py` validates the five normalized values, calculates the weighted score, and assigns a deterministic band.
4. The CLI prints the factors, score, and band. It does not send an alert or communicate with hardware or external services.

Key files:

| File | Purpose |
|---|---|
| `landslide_monitoring\__main__.py` | CLI arguments, JSON loading, input-shape checks, and console output |
| `landslide_monitoring\risk.py` | Factor validation, default weights, weighted score, and band boundaries |
| `landslide_monitoring\__init__.py` | Public Python API exports |
| `examples\demo_scenario.json` | Synthetic sample input; not field data |
| `tests\test_risk.py` | Score, weight, validation, and boundary tests |
| `tests\test_cli.py` | CLI success and invalid-input behavior tests |
| `Landslide_Monitoring_System_v6.pptx` | Project presentation describing the broader proposed system |

## Risk score and boundaries

For normalized input factors in `[0, 1]`, the simulator calculates:

`score = 0.30*deformation + 0.25*soil_moisture + 0.15*slope + 0.20*rainfall + 0.10*vegetation_change`

These are illustrative software defaults, not calibrated or validated weights.

| Score | Prototype band |
|---|---|
| `0 <= score < 0.30` | LOW |
| `0.30 <= score < 0.60` | MODERATE |
| `0.60 <= score < 0.80` | HIGH |
| `0.80 <= score <= 1.00` | CRITICAL |

An exact threshold belongs to the higher band. Labels are display categories, not probabilities, validated hazard levels, or warning thresholds. The simulator does not convert raw sensor readings into risk factors.

## Configuration

The CLI has one option, `--input`; otherwise it loads `examples\demo_scenario.json`. The JSON must contain a non-empty `scenario`, a non-empty `source`, and exactly five normalized factors. The default weights are defined in `landslide_monitoring\risk.py`. The Python API accepts a custom complete weight mapping that sums to 1, but the CLI has no weight or hardware configuration options. There are no configuration files for pins, credentials, networks, or external services.

## Setup and run

Requires Python 3.10 or later; there are no third-party dependencies. From the repository root:

```powershell
python --version
python -m landslide_monitoring
python -m landslide_monitoring --input examples\demo_scenario.json
```

The default input is the synthetic example. To use another scenario, provide a JSON object with a name, source description, and exactly five normalized factors:

```json
{
  "scenario": "synthetic-example",
  "source": "synthetic values; not field measurements",
  "factors": {
    "deformation": 0.45,
    "soil_moisture": 0.70,
    "slope": 0.52,
    "rainfall": 0.60,
    "vegetation_change": 0.35
  }
}
```

Values outside `[0, 1]`, booleans, non-numeric or non-finite values, missing factors, and unknown factors are rejected. The CLI exits with status `2` and an explanatory error instead of returning a score.

## Tests

Run the standard-library test suite from the repository root:

```powershell
python -m unittest discover -s tests -v
```

Tests cover the weighted score, exact band boundaries, invalid weights and inputs, and CLI behavior for valid and incomplete local data.

## Limitations and future work

- **Not an early-warning system.** The score is a software demonstration, not a prediction, probability, alert, or decision recommendation.
- **No firmware or hardware evidence in this repository.** Although the project team reports Arduino IDE/ESP32 use, the checkout does not include that firmware source or hardware validation results. Sensor models, placement, calibration, sampling, communications, and failover cannot be verified here.
- **No satellite processing.** No Sentinel data, InSAR displacement, NDVI, DEM, rainfall feed, or geospatial quality control is fetched or calculated. Satellite revisit intervals and weather-related limitations remain design considerations.
- **Unvalidated score.** The weighted sum does not capture uncertainty, temporal trends, local geology, rainfall duration/intensity, or consequences. Inputs and weights have not been calibrated against field observations.
- **No alerts or offline behavior.** The simulator has no internet calls, ThingSpeak, Twilio, GSM, SD logging, local database, buzzer, siren, or automatic action.
- **Human and institutional oversight required.** Any real warning capability requires qualified geotechnical and disaster-management review, site-specific validation, approved thresholds, redundancy, fail-safe procedures, and authorized communications.

Future work could add documented firmware and hardware test procedures, define validated sensor/data contracts, and separately develop satellite ingestion and alert pathways. Any operational claim would require reproducible field evidence and independent review.
