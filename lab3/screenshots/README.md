# Evidence to capture locally

Save genuine screenshots after running the API in your own environment. Suggested names:

1. `01_uvicorn_running.png` — terminal showing running server.
2. `02_swagger_ui.png` — endpoints and service title.
3. `03_get_dataset.png` — GET /dataset, HTTP 200.
4. `04_summary_valid.png` — POST /actions/summary, HTTP 200.
5. `05_outliers_valid.png` — POST /actions/outliers, HTTP 200.
6. `06_range_check.png` — POST /actions/range-check, HTTP 200.
7. `07_invalid_input.png` — POST /actions/summary with {"readings":[-5]}, HTTP 422.
8. `08_insufficient_data.png` — POST /actions/summary with {"readings":[null]}, HTTP 400.
9. `09_redoc.png` — alternative documentation.
10. `10_openapi.png` — generated OpenAPI JSON.
11. `11_tests.png` — your actual pytest run.

For each POST, click Try it out, enter the JSON request, then Execute. Include the response code and body in the screenshot. Do not include credentials or unrelated personal information. No screenshot is claimed as collected yet.
