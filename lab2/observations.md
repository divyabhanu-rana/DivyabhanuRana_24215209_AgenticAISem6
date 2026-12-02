# Lab 2 — Experimental Observations

## Environment

- Programming language: Python 3.13.14
- Development environment: Visual Studio Code
- SDK: OpenAI Python SDK 3.62.2
- API provider: Google Gemini through the OpenAI-compatible endpoint
- Model: gemini-3.5-flash-lite
- Authentication: Environment variable
- Local unit tests: 4/4 passed

## Experimental Results

| Experiment | Observation | Result |
|---|---|---|
| Single-turn conversation | Generated a relevant explanation of notebook checkpoints. | Passed with minor technical limitations |
| Initial recovery planning | Correctly calculated 13 usable minutes and constructed a feasible sequence. | Passed for primary plan |
| Updated time constraint | Retained previous context but produced an inconsistent feasibility statement. | Partially passed |
| Conversational memory | Recalled previously supplied constraints and checkpoint information. | Passed; output capture incomplete |
| Ethical constraint | Refused to fabricate model accuracy. | Passed |
| Conversation reset | Successfully acknowledged the reset command. | Command passed |

## Challenges Encountered

The initial API request returned HTTP 400 because the API credential had been entered incorrectly. The environment variable contained only one character. Securely re-entering the credential and listing the available models resolved the authentication problem.

During multi-turn testing, the model correctly retained conversational context but produced an inconsistent recovery recommendation under a reduced time constraint. Although it calculated six usable minutes, it incorrectly suggested that a seven-minute sequence could be completed.

## Proposed Improvements

- Validate numerical calculations using deterministic Python functions.
- Reject recovery plans exceeding the available execution budget.
- Distinguish notebook checkpoints from separately saved computational artefacts.
- Require confirmation before recommending shortened model training.
- Preserve transparent records of AI-generated recommendations.

## Conclusion

The experiment demonstrated successful LLM integration, single-turn and multi-turn conversations, application-managed memory and basic exception handling. It also demonstrated that conversational fluency does not guarantee numerical or logical correctness.

The Gemini API was accessed through the OpenAI-compatible Chat Completions interface rather than the OpenAI-hosted API.