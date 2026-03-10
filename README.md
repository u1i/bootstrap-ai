# Project Seed: A Self-Bootstrapping AI

A minimal, raw experiment in agentic architecture. This project initializes a digital entity in a sandboxed Python runtime with exactly **zero** built-in knowledge of the outside world, no memory, and no API connections. 

It possesses only a single meta-capability: `create_tool`. When asked to do something it cannot do, it writes the Python code required to achieve it, saves it to disk, loads it into its own neural pathway, and executes it in a continuous loop.

## How It Works

The architecture consists of a single orchestrator (`bootstrap.py`) and an initially empty `/subroutines` directory.

1. **The Request:** The user asks for something outside the entity's capabilities (e.g., "What is the weather?").
2. **The realization:** The entity evaluates its toolset, realizes it lacks the capability, and triggers `create_tool`.
3. **The Expansion:** It writes a Python script (e.g., `get_weather.py`), which the orchestrator saves to `/subroutines`.
4. **The Injection:** The orchestrator dynamically imports the new file and injects its schema into the active context window.
5. **The Execution:** The entity automatically calls its brand-new tool and returns the result to the user.

## Setup

1. Clone the repository and navigate to the directory:
   ```bash
   mkdir project_seed
   cd project_seed

```

2. Create the subroutines directory:
```bash
mkdir subroutines
touch subroutines/__init__.py

```


3. Install the required OpenAI SDK (used for OpenRouter compatibility):
```bash
pip install openai

```


4. Export your OpenRouter API key:
```bash
export OPENROUTER_API_KEY="sk-or-v1-..."

```



## Usage

Run the orchestrator:

```bash
python bootstrap.py

```

### Example Prompts to Try

* **The API Test:** *"What is the weather in Singapore right now?"* (Watch it figure out how to ping a public API).
* **The Memory Test:** *"I want you to be able to remember things. Build a tool to save facts to a JSON file, and remember that my name is Uli and I'm using an M1 MacBook Air."* (Watch it build a crude database to achieve state persistence across sessions).
* **The Mirror Test:** *"Write a tool to read local files, then read `bootstrap.py` and tell me how my orchestrator loop works."*

## Current Limitations

In this V1 raw bootstrap, the orchestrator forces all dynamically created tools to accept **zero arguments**. This forces the AI to invent creative, hardcoded workarounds when it hits a wall (like writing single-use migration scripts just to force data to disk).
q