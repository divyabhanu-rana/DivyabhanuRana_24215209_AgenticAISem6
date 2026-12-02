# Lab 2 – Gemini API integration via the OpenAI SDK

## Objective
Implement single-turn and multi-turn conversations via Gemini’s OpenAI-compatible Chat Completions endpoint, with secure credential handling, bounded conversational memory and basic error handling.

## Google Colab
1. Upload `KernelBack_Lab2.ipynb` at https://colab.research.google.com/ (File > Upload notebook).
2. Open the Secrets panel (key icon). Add `GEMINI_API_KEY` and enable notebook access. Never place the key in a code cell or output.
3. Run the cells in order. The default model is `gemini-flash-latest`; if unavailable, use the optional model-list cell to select a model available to your Gemini API project. The requests go to Google, not OpenAI. Confirm faculty acceptance of this substitution.
4. Capture actual outputs for single-turn, multi-turn memory, blank input and reset. Download the executed notebook (after checking that no secret appears anywhere) and replace the starter notebook in this folder.
5. Record observations in `observations.md` and save screenshots.

## Local Windows PowerShell (alternative)
```powershell
cd lab2
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$secure = Read-Host "Gemini API key" -AsSecureString
$env:GEMINI_API_KEY = [System.Net.NetworkCredential]::new('', $secure).Password
python assistant.py
Remove-Item Env:GEMINI_API_KEY
```

## How it works
The system message defines the assistant. `single_turn` sends only the persona and current query. `Conversation.ask` resends prior messages with the next user question and stores successful assistant replies, retaining at most six complete exchanges. Reset discards old history. This is application-level memory, not model retraining. Authentication, rate limits, connection failures and other HTTP errors have clear messages. The assistant recommends plans but does not execute notebook recovery operations.

## Offline checks
`python -m unittest test_assistant -v` uses a mocked API to verify message history and local error handling. It does not establish that a real API call succeeded. The notebook contains separate live demonstrations.

## References
- https://ai.google.dev/gemini-api/docs/openai
- https://developers.openai.com/api/reference/python/resources/chat/subresources/completions/methods/create
- https://developers.openai.com/api/docs/models
- BDA403-6N Unit 1 lecture slides, pages 15–19.
