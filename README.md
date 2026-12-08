# AI Agent

An OpenAI-compatible CLI coding agent that uses an OpenRouter model and a
restricted set of local tools. The agent can inspect a project, read source
files, execute Python scripts, and write files, while keeping every operation
inside a configured working directory.

The project includes `calculator/`, a sample Python application used by the
agent and for testing its file and process tools.

## Features

- Sends prompts to `openrouter/free` through the OpenRouter API
- Supports automatic tool calls across up to 20 iterations
- Lists files and directories with size and type information
- Reads text files with a configurable character limit
- Runs Python files with optional command-line arguments
- Creates or overwrites files within the permitted workspace
- Prevents tool operations outside `./calculator`
- Provides optional verbose token and tool-call output

## Requirements

- Python 3.13 or newer
- [uv](https://docs.astral.sh/uv/) for dependency and workspace management
- An OpenRouter API key

The Python dependencies are:

- `openai` 2.44.0
- `python-dotenv` 1.1.0

## Setup

1. Clone or download the repository and enter the project directory:

   ```bash
   cd ai-agent
   ```

2. Install the workspace dependencies:

   ```bash
   uv sync
   ```

3. Create an environment file in the project root:

   ```bash
   touch .env
   ```

4. Add your OpenRouter API key to `.env`:

   ```dotenv
   OPENROUTER_API_KEY=your_api_key_here
   ```

Do not commit `.env`; it is excluded by `.gitignore`.

## Usage

Run the agent with a natural-language request:

```bash
uv run python main.py "List the calculator files"
```

Examples:

```bash
uv run python main.py "Read calculator/pkg/calculator.py"
uv run python main.py "Run the calculator with 3 + 5"
uv run python main.py "Add a test for division by 100"
```

Enable verbose mode to print the prompt, model token usage, and each tool call:

```bash
uv run python main.py "Inspect calculator/tests.py" --verbose
```

If the model finishes with text rather than another tool call, the agent prints
`Final response:` and exits. It exits with an error if 20 iterations are reached
without a final response.

## Agent Tools

The agent exposes four tools to the model:

| Tool | Description |
| --- | --- |
| `get_files_info` | Lists a directory and reports file sizes and directory status |
| `get_file_content` | Reads up to 10,000 characters from a file |
| `run_python_file` | Executes a Python file with optional arguments and a 30-second timeout |
| `write_file` | Creates or overwrites a text file |

All paths supplied to these tools are interpreted relative to `./calculator`.
The tools reject absolute or parent-directory paths that leave the configured
workspace. The working directory is injected by `call_function.py`; individual
agent prompts do not need to provide it.

Tool behavior is configured in:

- `config.py`: working directory, read limit, and iteration limit
- `prompts.py`: system prompt given to the model
- `call_function.py`: tool schemas and function dispatch

## Sample Calculator

The `calculator/` workspace is an infix-expression calculator with a JSON CLI.
It supports `+`, `-`, `*`, and `/` and uses precedence, with left-to-right
evaluation at the same precedence level.

Run it directly:

```bash
cd calculator
python main.py "3 + 5"
```

Or from the repository root:

```bash
python calculator/main.py "3 + 5"
```

Example output:

```json
{
  "expression": "3 + 5",
  "result": 8
}
```

More examples:

```bash
python calculator/main.py "3 * 4 + 5"
python calculator/main.py "10 / 2"
python calculator/main.py "2 * 3 - 8 / 2 + 5"
```

## Testing

Run the calculator unit tests:

```bash
uv run python calculator/tests.py
```

The repository also includes direct smoke-test scripts for each agent tool:

```bash
uv run python test_get_files_info.py
uv run python test_get_file_content.py
uv run python test_run_python_file.py
uv run python test_write_file.py
```

The write smoke test modifies the sample text files and should be used in a
development workspace only.

## Project Structure

```text
ai-agent/
├── main.py                 # CLI entry point and agent iteration loop
├── config.py               # Working directory and execution limits
├── prompts.py              # Agent system prompt
├── call_function.py        # OpenAI tool definitions and dispatch
├── functions/
│   ├── get_files_info.py   # Directory listing tool
│   ├── get_file_content.py # Restricted file reader
│   ├── run_python_file.py  # Python subprocess tool
│   └── write_file.py       # Restricted file writer
├── test_*.py               # Manual tool smoke tests
└── calculator/
    ├── main.py             # Calculator command-line app
    ├── tests.py            # Calculator unit tests
    └── pkg/
        ├── calculator.py   # Expression evaluator
        └── render.py       # JSON output formatter
```

## Configuration

| Setting | Location | Default |
| --- | --- | --- |
| Working directory | `config.py` | `./calculator` |
| Maximum file read length | `config.py` | 10,000 characters |
| Maximum agent iterations | `config.py` | 20 |
| Python execution timeout | `run_python_file.py` | 30 seconds |
| Model | `main.py` | `openrouter/free` |

## Safety Notes

- The file tools enforce a common-path boundary before reading or writing.
- The process tool only runs `.py` files and captures stdout and stderr.
- The model cannot choose an arbitrary working directory because
  `call_function.py` overrides the injected `working_directory` value.
- The agent is intentionally connected to a local sample workspace; review
  tool actions before granting broader working-directory access.