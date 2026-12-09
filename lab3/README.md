# Lab 3 — ArchivePulse

**Student:** Divyabhanu Rana (24215209)  
**Class:** 6 BDA, B.Sc. Data Science, Third Year  
**Course:** BDA403-6N – Agentic AI

## Problem statement and objectives
Museums and historical archives may collect environmental sensor readings in storage spaces. Manually checking a series of humidity values can make unusual readings and missing observations easy to overlook. ArchivePulse exposes three deterministic analytical actions as a local REST API. The aim is to practise GET and POST routes, data validation, descriptive statistics, outlier detection and OpenAPI documentation without using an LLM or API key.

## Dataset
`data/humidity_readings.csv` contains 10 **synthetic** hourly observations from one fictional archive room. The fields are timestamp, location and relative humidity (percentage). There are nine numerical readings and one intentionally missing reading. One reading (80%) is deliberately unusual. These are not measurements from a real institution. The caller chooses any range to check; the example bounds are not conservation standards.

## Installation and execution (Windows PowerShell)
From this lab folder (or the root of the standalone Lab 3 repository):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

An existing activated semester virtual environment can also be used. Open `http://127.0.0.1:8000/docs` and use **Try it out → Execute**. Stop the server with Ctrl+C. No key, payment or hosting is needed. Swagger and ReDoc default HTML pages load their UI assets from a CDN, so browser access to those assets may be necessary.

## Endpoints and actions

| Method | Path | Purpose |
|---|---|---|
| GET | `/` | Welcome and service links |
| GET | `/dataset` | Read sample CSV as JSON |
| POST | `/actions/summary` | Mean, median, population standard deviation, minimum and maximum; count missing values |
| POST | `/actions/outliers` | Detect statistical outliers using the 1.5 × IQR rule |
| POST | `/actions/range-check` | Flag values outside caller-provided inclusive bounds |
| GET | `/docs` | Swagger UI |
| GET | `/redoc` | ReDoc |
| GET | `/openapi.json` | Generated OpenAPI schema |

The three custom actions process user-provided JSON rather than modifying the source file. Use `/dataset` to retrieve sample values, then pass the readings to any action. Missing entries (`null`) are omitted from calculations but counted; indices in flagged readings refer to the original list (zero-based). Standard deviation uses `ddof=0` (population). Quartiles use Pandas linear interpolation. An IQR outlier is a statistical flag, not proof of a broken sensor or dangerous conditions.

## Sample inputs and outputs

For summary and outliers:

```json
{"readings": [45, 46, 47, 48, 49, 50, 51, 52, 80, null]}
```

Actual summary response from the starter development tests:

```json
{"total":10,"valid":9,"missing":1,"mean":52.0,"median":49.0,"population_std":10.1325,"minimum":45.0,"maximum":80.0}
```

Actual outlier response:

```json
{"valid":9,"missing":1,"q1":47.0,"q3":51.0,"iqr":4.0,"lower_fence":41.0,"upper_fence":57.0,"outliers":[{"index":8,"value":80.0}]}
```

For range check:

```json
{"readings": [45, 46, 47, 48, 49, 50, 51, 52, 80, null], "lower":45,"upper":55}
```

Actual range response:

```json
{"valid":9,"missing":1,"lower":45.0,"upper":55.0,"within_range":8,"outside_range":[{"index":8,"value":80.0}],"outside_percent":11.1111}
```

The mean is higher than the median because the high reading pulls it upwards. The outlier rule calculates Q1=47, Q3=51, IQR=4 and fences 41 and 57. Only 80 lies outside these fences. The missing value is not treated as zero. For the illustrative 45–55 band, 1 of 9 valid readings is outside (11.1111%).

## Validation and errors
Pydantic rejects percentages below 0 or above 100, strings, booleans, empty lists, missing fields, unexpected fields and reversed bounds with HTTP 422. The analytical functions return HTTP 400 when insufficient valid data exists. Missing or unreadable sample CSV returns HTTP 500 with a controlled message. These checks prevent invalid or empty statistics.

## OpenAPI specification
The route definitions and Pydantic models generate the OpenAPI schema, including request and response types and operation IDs. `openapi.json` was generated from the application, not manually written. To regenerate after changes, start the server and, in a second PowerShell terminal in this folder:

```powershell
Invoke-WebRequest http://127.0.0.1:8000/openapi.json -OutFile openapi.json
```

## Testing, results and learning outcomes
See [test_results.md](test_results.md) for actual starter-development test results (20 automated tests passed and live loopback HTTP requests passed). These were obtained in the assistant's development environment. Run the tests yourself and capture real Swagger screenshots as described in [screenshots/README.md](screenshots/README.md). Add your own results and any improvements, then finish [reflection.md](reflection.md).

The exercise illustrates REST methods, typed request/response models, missing-data handling, descriptive statistics, statistical outlier flags, error status codes and automatically generated API contracts. It does not implement an autonomous AI agent or production monitoring system.

## Sources and AI assistance
- https://fastapi.tiangolo.com/tutorial/body/
- https://fastapi.tiangolo.com/tutorial/testing/
- https://fastapi.tiangolo.com/tutorial/metadata/
- https://pandas.pydata.org/docs/

AI assistance was used for the starter implementation, synthetic dataset, initial tests and documentation. The student must run and review the code, verify results, document actual changes and provide their own reflection and screenshots.
