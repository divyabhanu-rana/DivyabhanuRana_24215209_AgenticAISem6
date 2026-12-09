# Learning Reflection – Lab 3

## Why did you select this particular application?

I selected museum archive sensor analysis because I wanted to explore a less conventional application of data science. Environmental readings provide an interesting dataset for statistical analysis and anomaly detection.

## How does your API address a data science problem?

The API processes humidity readings, handles missing values, calculates descriptive statistics and identifies unusual observations. It makes these operations accessible through REST endpoints.

## What custom actions did you implement?

I implemented three custom actions:

- Descriptive statistical analysis
- Outlier detection using the interquartile range method
- Range-based analysis using user-defined boundaries

## What is the significance of the OpenAPI specification?

The OpenAPI specification provides a structured description of the API, including its endpoints, request parameters, input schemas and responses. FastAPI generates this automatically and makes interactive testing possible through Swagger UI.

## What challenges did you encounter, and how did you resolve them?

Initially, the Lab 3 directory was not available in my local repository. After organising the project files and installing the required dependencies, I successfully executed all 20 automated tests. I also explored how the API handles invalid numerical inputs and missing observations.

A dependency deprecation warning appeared during testing, but it did not prevent the tests from passing.

## What improvements would you make in the future?

I would introduce CSV file uploads, historical trend analysis, graphical visualisations and support for multiple environmental sensors. The API could also be integrated with an AI agent that selects analytical actions based on natural-language requests.