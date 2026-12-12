# Learning Reflection – Lab 4

## Why did you select this particular application?

I selected historic bell acoustic inspection because it is an unusual application of data science. Comparing measured frequencies with target frequencies provides a simple but meaningful example of sequential data processing.

## What is the role of Semantic Kernel in your application?

Semantic Kernel provides an interface through which native Python functions can be registered as plugins and invoked when required.

## What functions did you develop, and how are they connected?

The application contains three main functions: clean_records(), analyse_deviation() and generate_report(). The first function validates the dataset, the second calculates frequency deviations and the third summarises the analysed records.

The output of each function becomes the input of the next function.

## How does the service wrapper manage function execution?

The service wrapper initializes the Kernel, registers the plugin and invokes the functions in the required sequence. It also handles execution errors and transfers intermediate results between functions.

## How does function chaining improve data processing and automation?

Function chaining reduces the need to execute every processing operation manually. It also separates the workflow into reusable functions, making individual components easier to test and modify.

## What challenges did you encounter, and how did you resolve them?

Handling missing measurements, duplicate identifiers and invalid frequency values required input validation. I also tested negative thresholds and missing files to understand how the wrapper handles unsuccessful function invocations.

All 18 automated tests passed. Comparing manual execution with Semantic Kernel execution helped me verify that both approaches produced identical results.

## How would you extend your application?

I would add support for multiple acoustic measurements per bell, historical frequency analysis and graphical visualisations. The workflow could also be exposed through a FastAPI service or connected to an AI agent capable of selecting suitable analytical functions.