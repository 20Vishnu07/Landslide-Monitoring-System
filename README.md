# Hybrid Satellite and IoT-Based Landslide Monitoring and Early Warning System

> **Prototype / simulation only.** This repository implements a local, deterministic weighted-score demonstration using synthetic, already-normalized inputs. It does not connect to sensors or satellite services, issue alerts, or provide a validated landslide prediction or public warning system.

## Problem and intended use

Landslide monitoring can combine slow-changing terrain context with local observations. The presentation proposes Sentinel-1 deformation context, Sentinel-2 vegetation indices, a DEM-derived slope layer, rainfall, and ground sensor nodes. This repository turns the presentation's five-factor weighted formula into a small, runnable prototype so its assumptions and threshold behavior can be inspected and tested.

The prototype is intended for software demonstration and discussion of system design only. It is not suitable for operational monitoring, evacuation, public-safety, land-use, or engineering decisions.

## What is implemented

- A dependency-free Python command-line simulator that loads local JSON input.
- A transparent five-factor weighted sum and the presentation's four risk bands.
- Strict validation: all factors must be present, finite, numeric, and between 0 and 1; invalid or missing inputs produce an error and no score.
- A clearly labeled synthetic demo scenario and focused unit/CLI tests.

There is no firmware, hardware integration, satellite processing, cloud upload, database, SMS, siren control, or live warning behavior in this MVP. The project name reflects the proposed concept, not a deployed system.

## Proposed architecture and current implementation boundary

```mermaid
flowchart LR
    S1[Sentinel-1 InSAR<br/>repeat-pass context] --> P[Proposed Python<br/>satellite processor]
    S2[Sentinel-2 NDVI<br/>B8 / B4] --> P
    D[DEM slope] --> P
    R[Rainfall observation] --> C
    N[Proposed ESP32 ground nodes<br/>moisture / tilt / weather] -->|ESP-NOW| C[Proposed central ESP32]
    P -. proposed upload .-> T[ThingSpeak]
    C -. proposed upload .-> T
    T -. online SMS concept .-> SMS[Twilio]
    N -. offline concept .-> RP[Local Raspberry Pi<br/>database / logs]
    RP -. proposed local outputs .-> A[Buzzer / LEDs / display]
    J[Local normalized JSON<br/>synthetic demo] --> M[Implemented local<br/>weighted-score simulator]
    M --> O[Console score and band<br/>not an alert]
```

Only the local JSON-to-score path is implemented. Every other node in the diagram is a proposal from the presentation, not a claim about working hardware or services. The deck's satellite context is not real-time: Sentinel-1 repeat passes are described as roughly 6–12 days apart, and Sentinel-2 optical observations can be limited by clouds. Those intervals and limitations do not become live measurements in this simulator.

## Formula, weights, and band boundaries

For normalized factor values \(x_i \in [0,1]\), the score is:

`score = W1*deformation + W2*soil_moisture + W3*slope + W4*rainfall + W5*vegetation_change`

The prototype defaults are **illustrative software choices only**:

| Factor | Default weight |
|---|---:|
| Deformation | 0.30 |
| Soil moisture | 0.25 |
| Slope | 0.15 |
| Rainfall | 0.20 |
| Vegetation change | 0.10 |
| **Total** | **1.00** |

These weights are not provided as calibrated values by the presentation and have not been fitted or validated against field observations. Do not interpret them as scientifically established importance values.

The presentation's percentage bands are implemented with a deterministic boundary convention: an exact boundary belongs to the higher band.

| Score | Prototype band |
|---|---|
| `0 <= score < 30%` | LOW |
| `30% <= score < 60%` | MODERATE |
| `60% <= score < 80%` | HIGH |
| `80% <= score <= 100%` | CRITICAL |

Band labels are display categories, **not calibrated probabilities, hazard levels, or warning thresholds**. Any operational thresholds and weights would require site-specific expert review, ground-truth data, calibration, validation, and an authorized warning protocol.

## Input and sensor assumptions

Run the simulator with a JSON file containing a scenario name, a description of its source, and exactly five normalized factors. See [`examples/demo_scenario.json`](examples/demo_scenario.json). Each factor is a **risk indicator**, not a raw physical reading:

- `deformation`: could eventually use validated Sentinel-1 InSAR context; repeat-pass observations are not real-time, and vegetation can limit InSAR quality.
- `soil_moisture`: could eventually use a calibrated capacitive soil-moisture sensor. The prototype does not convert ADC counts or moisture percentages into this factor.
- `slope`: could eventually use a DEM-derived slope layer. Slope is primarily terrain context and is not a changing sensor measurement.
- `rainfall`: could eventually use a validated local gauge or other suitable rainfall source. No mm-to-risk conversion is implemented.
- `vegetation_change`: could eventually use a carefully quality-controlled Sentinel-2 NDVI time series calculated from bands B8 and B4. Cloud contamination and seasonal variation matter; an NDVI decrease alone does not establish landslide activity.

The proposed ground-node hardware also includes an MPU6050 for tilt/vibration and a DHT22 for temperature/humidity, with ESP32 nodes sending data to a central ESP32 via ESP-NOW. Those readings are **not extra weighted factors** in the current formula and are not ingested by this code. In particular, mapping MPU6050 readings to the deformation factor would need a defined measurement model and field validation. The slide's central Raspberry Pi/local database, cached satellite context, SD logging, buzzer/siren, LEDs/display, optional GSM SMS, ThingSpeak upload, and online Twilio SMS are design proposals only.

The normalized demo values are synthetic. Replace them only with traceable, quality-controlled values and a documented normalization method; do not silently substitute raw sensor values or fill missing data with zero. This program rejects incomplete factors and does not model sensor age, quality flags, connectivity, or stale satellite context.

## Setup and run

Requires Python 3.10 or later; there are no third-party dependencies.

From the repository root:

```powershell
python --version
python -m landslide_monitoring
```

The default command loads the synthetic example. To use another local scenario:

```powershell
python -m landslide_monitoring --input path\to\scenario.json
```

Example input shape:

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

## Safety boundaries and limitations

- **Not an early-warning system.** The score is a software demonstration, not a prediction, probability, alert, or decision recommendation.
- **No hardware or field validation.** Sensor models, placement, calibration, sampling, normalization, communications, and failover are unverified assumptions from the proposed design.
- **No satellite processing.** No Sentinel data, InSAR displacement, NDVI, DEM, rainfall feed, or geospatial quality control is fetched or calculated.
- **No alert path.** The simulator has no internet calls, Twilio, GSM, ThingSpeak, buzzer, siren, or automatic action.
- **Incomplete hazard model.** The weighted sum does not capture interactions, uncertainty, temporal trends, local geology, rainfall duration/intensity, or consequences. A normalized score must not be read as a likelihood.
- **No missing-data or freshness model.** Missing factors stop scoring; stale inputs are not detected. Production use would need provenance, timestamps, quality checks, secure storage, and explicit degraded/offline behavior.
- **Human and institutional oversight required.** Any real warning capability requires qualified geotechnical and disaster-management review, site-specific validation, approved thresholds, redundancy, fail-safe procedures, and authorized communications.

## Roadmap

1. Define site-specific data contracts, units, provenance, timestamps, uncertainty, and quality/freshness handling.
2. Obtain qualified review and field datasets; specify and validate factor normalization, weights, thresholds, and performance measures before considering operational use.
3. Build isolated sensor adapters for ESP32/ESP-NOW and the proposed sensor models, with calibration procedures and hardware-in-the-loop tests.
4. Add offline persistence and replayable event logs on a local gateway; demonstrate disconnection and recovery without claiming warning availability.
5. Add independently tested Sentinel-1, Sentinel-2, DEM, and rainfall ingestion with product-quality metadata and appropriate temporal limits.
6. Only after governance and validation, evaluate alert integrations with explicit authorization, audit logs, human review, and tested fail-safe behavior.
