# Smart Coding Agent

A powerful AI-powered coding assistant with support for **local Ollama models** and cloud APIs (OpenAI, Anthropic). Features both a CLI and a modern Streamlit web interface.

## Features

- **Code Generation**: Generate code from natural language descriptions
- **Code Refactoring**: Improve code quality, readability, and performance
- **Bug Fixing**: Identify and fix bugs with detailed explanations
- **Code Analysis**: Comprehensive code review and quality assessment
- **Code Explanation**: Understand complex code with clear explanations
- **Test Generation**: Automatically generate unit tests
- **Code Conversion**: Translate code between programming languages
- **Documentation**: Add/improve code documentation
- **CSV/Excel Support**: Read, write, and analyze data files

## LLM Providers

| Provider | Type | API Key Required | Best For |
|----------|------|------------------|----------|
| **Ollama** | Local | No | Privacy, offline use, no cost |
| **OpenAI** | Cloud | Yes | GPT-4o, high quality |
| **Anthropic** | Cloud | Yes | Claude, long context |

## Quick Start

### 1. Installation

```bash
cd "/home/gitaa/Agentic AI/Coding_agent"

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

```bash
# Copy example config
cp .env.example .env

# Edit .env to set your preferred provider
# Default is Ollama (local)
```

### 3. Start Ollama (if using local models)

```bash
# Install Ollama from https://ollama.ai
# Then pull a model:
ollama pull llama3.2

# Start Ollama server (if not auto-started):
ollama serve
```

### 4. Run the Application

**Streamlit Web Interface (Recommended):**
```bash
streamlit run app.py
```

**CLI Interface:**
```bash
python main.py
```

## Web Interface

The Streamlit interface provides:

- **Chat Tab**: Natural conversation with the coding agent
- **Tools Tab**: Direct access to specific tools (generate, refactor, fix, etc.)
- **Data Tab**: Upload and analyze CSV/Excel files
- **Settings**: Switch providers and models on-the-fly

### Screenshots

The interface includes:
- Provider selection (Ollama/OpenAI/Anthropic)
- Model selection (auto-detects available Ollama models)
- Connection testing
- Code syntax highlighting
- Side-by-side code comparison

## CLI Usage

### Interactive Mode

```bash
python main.py
```

### Commands

| Command | Description |
|---------|-------------|
| `help` | Show available commands |
| `quit` | Exit the application |
| `clear` | Clear conversation |
| `/generate <desc>` | Generate code |
| `/refactor` | Refactor code |
| `/fix` | Fix bugs |
| `/analyze` | Analyze code |
| `/test` | Generate tests |

## Python API

```python
from agents.coding_agent import CodingAgent

# Use Ollama (default)
agent = CodingAgent()

# Or specify provider
agent = CodingAgent(provider="openai")

# Chat naturally
response = agent.chat("Create a Python function to validate emails")
print(response)

# Use specific tools
result = agent.code_tools.generate_code(
    description="Sort a list of dictionaries by key",
    language="python"
)
print(result['code'])
```

## Project Structure

```
Coding_agent/
├── agents/
│   └── coding_agent.py      # Main agent orchestrator
├── tools/
│   ├── code_tools.py        # Code manipulation tools
│   └── file_tools.py        # File handling tools
├── utils/
│   └── llm_client.py        # Unified LLM client
├── examples/
│   └── example_usage.py     # Usage examples
├── app.py                   # Streamlit web interface
├── main.py                  # CLI entry point
├── config.py                # Configuration
├── requirements.txt         # Dependencies
├── .env.example            # Environment template
└── README.md
```

## Recommended Ollama Models

| Model | Size | Best For |
|-------|------|----------|
| `llama3.2` | 3B/8B | General coding, fast |
| `codellama` | 7B/13B/34B | Code-specific tasks |
| `deepseek-coder` | 6.7B/33B | Code generation |
| `qwen2.5-coder` | 7B | Code tasks |
| `mistral` | 7B | Fast, general purpose |

Pull models with:
```bash
ollama pull llama3.2
ollama pull codellama
```

## Environment Variables

```bash
# Provider: ollama, openai, or anthropic
LLM_PROVIDER=ollama

# Ollama settings
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2

# OpenAI settings (if using)
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o

# Anthropic settings (if using)
ANTHROPIC_API_KEY=sk-ant-...
ANTHROPIC_MODEL=claude-sonnet-4-20250514

# Agent settings
MAX_TOKENS=4096
TEMPERATURE=0.1
```

## Requirements

- Python 3.8+
- Ollama (for local models) or API keys for cloud providers
- See `requirements.txt` for Python dependencies

## License

MIT License
