# Starter implementation: actual development test results

These results were obtained in the assistant’s Linux development environment, not on the student’s Windows machine. Browser-based Swagger execution and personal reflection remain to be completed by the student.

- Python 3.13.5
- fastapi 0.128.2, uvicorn 0.48.0, pandas 2.2.3, pydantic 2.13.5, httpx 0.28.1, pytest 9.0.2
- Automated tests: 20 passed.
- Initial test failure: the expected population standard deviation was incorrectly entered as 10.1860. Independent verification with `statistics.pstdev` gave 10.132456102380443. Corrected the test reference, not the API calculation.
- Uvicorn loopback HTTP smoke test (port 8765):

```text
GET /: HTTP 200
GET /dataset: HTTP 200
GET /docs: HTTP 200
GET /redoc: HTTP 200
GET /openapi.json: HTTP 200
POST /actions/summary: HTTP 200
{"total":10,"valid":9,"missing":1,"mean":52.0,"median":49.0,"population_std":10.1325,"minimum":45.0,"maximum":80.0}
POST /actions/outliers: HTTP 200
{"valid":9,"missing":1,"q1":47.0,"q3":51.0,"iqr":4.0,"lower_fence":41.0,"upper_fence":57.0,"outliers":[{"index":8,"value":80.0}]}
POST /actions/range-check: HTTP 200
{"valid":9,"missing":1,"lower":45.0,"upper":55.0,"within_range":8,"outside_range":[{"index":8,"value":80.0}],"outside_percent":11.1111}
POST /actions/summary: HTTP 422
{"detail":[{"type":"greater_than_equal","loc":["body","readings",0],"msg":"Input should be greater than or equal to 0","input":-5,"ctx":{"ge":0.0}}]}
POST /actions/summary: HTTP 400
{"detail":"At least 1 valid reading(s) required."}
POST /actions/outliers: HTTP 400
{"detail":"At least 4 valid reading(s) required."}
POST /actions/range-check: HTTP 422
{"detail":[{"type":"value_error","loc":["body"],"msg":"Value error, lower must be less than or equal to upper","input":{"readings":[50],"lower":60,"upper":40},"ctx":{"error":{}}}]}
```

The docs routes returned HTTP 200; this verifies the HTML routes, not browser rendering or interactive Swagger testing.
