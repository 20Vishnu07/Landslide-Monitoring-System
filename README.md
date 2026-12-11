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

## Architecture and implementation boundary

```mermaid
flowchart LR
    S1[Proposed Sentinel-1 InSAR] -.-> P[Proposed satellite processing]
    S2[Proposed Sentinel-2 NDVI] -.-> P
    D[Proposed DEM slope] -.-> P
    R[Proposed rainfall data] -.-> F
    N[Proposed ESP32 sensor nodes<br/>moisture / tilt / weather] -. ESP-NOW concept .-> C[Proposed central ESP32]
    P -. proposed context .-> F[Proposed data fusion]
    C -. proposed sensor data .-> F
    F -. proposed .-> T[ThingSpeak / alert integrations]
    T -. proposed .-> A[Twilio / local warning]
    J[Local normalized JSON<br/>synthetic demo] --> M[Implemented Python<br/>weighted-score simulator]
    M --> O[Console score and band<br/>not an alert]
```

Only the local JSON-to-score path is implemented. The satellite, ESP32, data-fusion, cloud, alert, and offline-warning nodes are proposed architecture. No Arduino code or hardware workflow can be built or uploaded from this repository.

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

The presentation proposes soil-moisture sensing, MPU6050 tilt/vibration, DHT22 temperature/humidity, ESP32 nodes, and ESP-NOW. None of those components is connected to this code. In particular, MPU6050 readings are not an implemented deformation measurement, and the simulator has no model for sensor freshness, calibration, or missing-data recovery.

## Run the simulator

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
