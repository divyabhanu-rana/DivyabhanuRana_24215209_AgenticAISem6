# Testing Results – BellTrace

## Execution Environment

- Operating system: Windows 11
- Development environment: Visual Studio Code
- Framework: Microsoft Semantic Kernel
- Execution method: Python CLI
- API credentials: Not required

## Automated Testing

Command:

`python -m unittest discover -s tests -v`

All 18 tests passed in 0.240 seconds. These included 12 native function tests and six Semantic Kernel integration tests.

The tests covered data cleaning, duplicate detection, missing values, malformed CSV input, frequency deviation, threshold boundaries, plugin registration and function-chain execution.

## Experimental Results

| Experiment | Actual observation | Result |
|---|---|---|
| Complete function chain | All three stages executed and generated JSON outputs. | Pass |
| Individual functions | Registered functions were invoked separately. | Pass |
| Manual execution | Native Python functions produced the expected results. | Pass |
| Comparison mode | Manual and Semantic Kernel outputs matched at all three stages. | Pass |
| Alternative dataset | Three valid records, two exclusions and one flagged record. | Pass |
| Invalid dataset | Rejected because no valid records remained. | Pass |
| Negative threshold | Rejected with a validation error. | Pass |
| Missing CSV file | File-not-found error was handled. | Pass |

## Primary Dataset Results

- Total records: 6
- Valid records: 4
- Excluded records: 2
- Deviation threshold: 1.5%
- Flagged bells: B002 and B005
- Flagged percentage: 50%
- Mean signed deviation: 0.25%
- Mean absolute deviation: 1.25%
- Maximum absolute deviation: 2%

## Alternative Dataset Results

- Total records: 5
- Valid records: 3
- Excluded records: 2
- Deviation threshold: 3%
- Flagged bell: C003
- Flagged percentage: 33.3333%
- Mean absolute deviation: 2%
- Maximum absolute deviation: 5%

## Observations

Semantic Kernel successfully executed the registered native functions in sequence. The output from each function was transferred to the next processing stage.

The invalid-input experiments demonstrated that the workflow terminates when an operation fails rather than continuing with invalid data. Error messages generated during these experiments were expected.

The results of manual and automated execution were identical, demonstrating that the wrapper preserved the underlying calculation logic.

## Limitations

The datasets are synthetic and the deviation thresholds are illustrative. The application identifies measurements requiring further review but does not provide an acoustic restoration diagnosis.

The workflow follows a predefined sequence and does not independently select or rearrange functions.