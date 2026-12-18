# Gemini Text Summarizer

A Python command-line application that sends text to the Google Gemini API and prints a concise summary.

## Features

- Securely reads the Gemini API key from the `GEMINI_API_KEY` environment variable.
- Limits input text to 200 words before sending it to the API.
- Uses the `gemini-3.5-flash-lite` model.
- Handles authentication, HTTP, network, rate-limit, and timeout errors.
- Writes application events to `summarization_api.log` and the terminal.

## Requirements

- Python 3.10 or newer
- `pip`
- A Google Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey)

## Project Structure

```text
week3-assignment-clv/
├── src/
│   ├── __init__.py
│   └── main.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

| File | Purpose |
| --- | --- |
| `src/main.py` | Application code, configuration constants, API request, and output logic |
| `src/__init__.py` | Marks `src` as a Python package |
| `.env.example` | Example template for the required environment variable |
| `requirements.txt` | Python package dependencies |
| `.gitignore` | Files and directories that Git should not track |
| `README.md` | Installation and usage documentation |

## Installation

### 1. Clone the repository

```bash
git clone <REPOSITORY_URL>
cd week3-assignment-clv
```

Replace `<REPOSITORY_URL>` with the URL of this repository.

### 2. Create and activate a virtual environment

**Linux or macOS**

```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows Command Prompt**

```cmd
python -m venv venv
venv\Scripts\activate
```

**Windows PowerShell**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

## Configure the API Key

The application requires `GEMINI_API_KEY`. Set it in the terminal used to run the application.

**Linux or macOS**

```bash
export GEMINI_API_KEY="YOUR_API_KEY"
```

**Windows Command Prompt**

```cmd
set GEMINI_API_KEY=YOUR_API_KEY
```

**Windows PowerShell**

```powershell
$env:GEMINI_API_KEY="YOUR_API_KEY"
```

The variable is available only in the current terminal session. Set it again when opening a new terminal.

> Never commit an API key, place it directly in `src/main.py`, or share it publicly.

### About `.env.example`

`.env.example` documents the expected environment variable:

```text
GEMINI_API_KEY=your_gemini_api_key_here
```

The current application does not automatically load a `.env` file. It reads the variable through `os.getenv()` from the operating-system environment. Export the variable in the terminal or configure it in the Python environment/IDE run configuration.

## Run the Application

From the project root, run:

```bash
python -m src.main
```

The application:

1. Reads `GEMINI_API_KEY`.
2. Uses the built-in `sample_text`.
3. Counts the words in the original text.
4. Truncates the text to `MAX_WORDS` if necessary.
5. Builds a summarization prompt.
6. Sends a POST request to the Gemini API.
7. Extracts the summary from the JSON response.
8. Prints the original word count and summary.

## Understanding the Variables

Variables determine the application's input, request settings, state, and output. They are defined in `src/main.py`.

### Environment variable

| Name | Location | Required | Default | Purpose |
| --- | --- | --- | --- | --- |
| `GEMINI_API_KEY` | Operating-system environment | Yes | None | Authenticates the application with the Gemini API |

The application exits with an error if this value is missing or if Gemini rejects it. If the key is left unset, `load_api_key()` raises `ValueError`.

### Module-level constants

These values are written in Python uppercase and are intended to remain unchanged during a normal run.

| Name | Current value | Purpose |
| --- | --- | --- |
| `MAX_WORDS` | `200` | Maximum number of words sent to Gemini |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite` | Gemini model used for the request |
| `API_URL` | Constructed from `GEMINI_MODEL` | Full Gemini `generateContent` endpoint |

`API_URL` is derived automatically:

```text
https://generativelanguage.googleapis.com/v1beta/models/
{GEMINI_MODEL}:generateContent
```

Changing `GEMINI_MODEL` changes the model name in `API_URL`.

### Request configuration variables

These values control the API request inside `summarize_text()`.

| Name | Type | Current value | Purpose |
| --- | --- | --- | --- |
| `headers` | Dictionary | Content type and API key | Tells Gemini that the request body uses JSON and authenticates without putting the key in the URL |
| `payload` | Dictionary | `contents` + `generationConfig` | Contains the prompt and generation settings |
| `prompt` | String | “Summarize the following text...” | Instruction sent to the model |
| `maxOutputTokens` | Integer | `150` | Maximum response length in tokens |
| `timeout` | Integer | `15` | Maximum request time in seconds |

### Runtime variables

| Name | Type | Meaning |
| --- | --- | --- |
| `api_key` | `str` | Secret key returned by `load_api_key()` |
| `sample_text` | `str` | Built-in text supplied to the summarizer |
| `original_word_count` | `int` | Number of words in `sample_text` before truncation |
| `processed_text` | `str` | Text that is actually sent to Gemini; it may be truncated |
| `was_truncated` | `bool` | `True` when the text exceeded `MAX_WORDS`; otherwise `False` |
| `summary` | `str` | Generated summary returned by the API |
| `response` | `requests.Response` | HTTP response object returned by `requests.post()` |
| `data` | `dict` | Parsed JSON response body |

Some of these names exist only inside a function and are not available outside that function. For example, `api_key` is a local variable in `main()`, while `MAX_WORDS` is defined at module level.

### How text truncation works

`truncate_text(text, max_words)` splits text on whitespace and keeps at most `max_words` words:

```python
words = text.split()
```

- Input with 200 words or fewer is unchanged.
- Input with more than 200 words keeps the first 200 words.
- `was_truncated` becomes `True` when truncation occurs.
- Only the original word count is displayed; the displayed count is not replaced by the truncated count.

## Example Output

```text
============================================================
                 GEMINI TEXT SUMMARIZATION
============================================================
Original word count : 116 words
------------------------------------------------------------
SUMMARY:

Artificial Intelligence and LLMs are transforming
software development through APIs such as Google Gemini.
============================================================
```

The generated summary may vary between requests.

## Logging and Troubleshooting

The application creates `summarization_api.log` in the current working directory and also prints informational messages to the terminal.

The log may record:

- Requests sent to Gemini
- HTTP response status codes
- Authentication failures
- Network failures
- Rate-limit errors
- Request timeouts
- Debug details about API responses

| Error | Likely cause | Solution |
| --- | --- | --- |
| `Missing API key` | `GEMINI_API_KEY` is not set | Set the environment variable in the active terminal |
| `Missing API key` in PowerShell after using `set GEMINI_API_KEY=...` | `set` does not set process environment variables in PowerShell | Use `$env:GEMINI_API_KEY="YOUR_API_KEY"` instead |
| `Permission denied` for `venv\Scripts\python.exe` | The virtual environment is being recreated while active, so its Python executable is in use | Create the environment once. If its prompt starts with `(venv)`, skip `python -m venv venv` and continue with installation or running the app |
| `API request timed out` | The request exceeded 15 seconds | Check the network and try again |
| `HTTP 400` | Invalid request or parameters | Verify the model name and payload configuration |
| `HTTP 404` | Model ID or endpoint was not found or is unavailable to the API key | Check the model ID and its availability for your API key |
| `Invalid API key (403/401)` | API key is missing, invalid, or unauthorized | Create or verify the key in Google AI Studio |
| `Rate limit exceeded (429)` | Too many requests were sent | Wait before trying again |
| `Request failed` | A network or request error occurred | Check internet connectivity and proxy settings |

The project uses `gemini-3.5-flash-lite`, the recommended replacement for the retired `gemini-2.5-flash` model. API keys are sent in the `x-goog-api-key` request header, not as URL parameters.

For PowerShell, set the key and run the application in the same terminal:

```powershell
$env:GEMINI_API_KEY="YOUR_API_KEY"
python -m src.main
```

PowerShell's `set` command does not export a variable for Python to read with `os.getenv()`. Also, do not rerun `python -m venv venv` while that environment is active; simply use the active environment. If you open a new terminal, activate the existing environment and set the API key again.

## Deactivate the Virtual Environment

```bash
deactivate
```

This command works with the virtual environments described above.

## Quick Start

**Linux/macOS**

```bash
cd week3-assignment-clv
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
export GEMINI_API_KEY="YOUR_API_KEY"
python -m src.main
```

**Windows PowerShell**

```powershell
cd week3-assignment-clv
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
$env:GEMINI_API_KEY="YOUR_API_KEY"
python -m src.main
```

## Technologies

| Technology | Purpose |
| --- | --- |
| Python | Application programming language |
| `requests` | Sends HTTP requests to the Gemini API |
| Google Gemini API | Generates the text summary |
| Python `logging` | Records application events |
| JSON | Formats requests and parses responses |
