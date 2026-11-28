# Jarvis — An Autonomous AI Agent

**A local-first, OpenClaw-inspired personal AI agent built with Python, LangChain, LangGraph and Ollama.**

Jarvis is an experimental autonomous AI assistant designed to go beyond traditional LLM-based conversations. Instead of simply generating text, it can reason about user requests, select appropriate tools, execute tasks, interact with files and operate within configurable permission boundaries.

The project focuses on building a modular AI agent runtime with tool calling, controlled execution, persistent sessions, memory, task planning and multi-agent capabilities.

> **Project Status:** Active Development 🚧

---

## Overview

Traditional chatbots primarily respond to user messages. Jarvis aims to bridge the gap between conversational AI and autonomous task execution.

Powered by locally hosted LLMs through Ollama and orchestrated using LangChain, Jarvis follows a tool-calling workflow:

1. Understand the user's request.
2. Determine whether a tool is required.
3. Select the appropriate tool and generate its arguments.
4. Validate the requested operation.
5. Execute the operation or request human approval.
6. Process the tool result and generate a final response.

The objective is to build a personal AI agent that can perform useful tasks while keeping execution controlled, transparent and secure.

## Core Features

### 1. LLM-powered reasoning
- Local LLM inference through Ollama.
- LangChain integration for model interaction.
- Structured tool calling.
- Configurable model parameters.
- Modular model configuration.

### 2. Tool calling and execution
- Python functions exposed as agent tools.
- Tool selection based on user instructions.
- File creation, reading and management.
- Extensible architecture for adding new tools.
- Tool execution results returned to the LLM.

### 3. Human-in-the-loop approval
- Approval-based execution for sensitive operations.
- Explicit approval or rejection before gated actions.
- Separation between read-only and state-modifying tools.
- Designed to prevent uncontrolled autonomous execution.

### 4. Workspace isolation
- Dedicated workspace for agent-generated files.
- Path validation to prevent directory traversal.
- Controlled access to project files.
- Restricted execution environment.

### 5. Extensible agent architecture
Planned architectural capabilities include:
- Short-term conversational memory.
- Long-term semantic memory.
- Multi-step planning and task execution.
- Specialized sub-agents.
- Web search and browser automation.
- Scheduled background tasks.
- FastAPI backend and optional React interface.

---

## Technology Stack

| Category | Technologies |
|---|---|
| Language | Python 3.12 |
| LLM Runtime | Ollama |
| LLM Integration | LangChain |
| Agent Orchestration | LangGraph |
| Model Integration | ChatOllama |
| Embeddings | Ollama Embeddings |
| Configuration | Pydantic Settings, Python Dotenv |
| Backend | FastAPI |
| Memory / Storage | SQLite, FAISS |
| Browser Automation | Playwright |
| Testing | Pytest |
| Version Control | Git |

---

## Architecture

Jarvis is designed around modular components that separate reasoning, execution, security and persistence.

```text
                    USER
                      |
                      v
              CLI / API / UI
                      |
                      v
             JARVIS AGENT
                      |
                Local LLM
                 (Ollama)
                      |
                      v
              Tool Selection
                      |
                      v
              Permission Layer
                      |
             +--------+--------+
             |                 |
             v                 v
        Auto-approved     Approval Required
          Operations        Operations
             |                 |
             |            Human Decision
             |                 |
             +--------+--------+
                      |
                      v
                Tool Execution
                      |
                      v
                Tool Results
                      |
                      v
                Local LLM
                      |
                      v
                Final Response
```

The architecture is intended to evolve into a multi-layer agent system:

- **Interface Layer:** CLI, API and optional frontend.
- **Agent Layer:** LLM-powered reasoning and orchestration.
- **Tool Layer:** File management, shell, web and other capabilities.
- **Security Layer:** Validation, permissions and approval workflows.
- **Memory Layer:** Conversation checkpoints and long-term memory.

---

## Project Structure

```text
jarvis/
│
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── llm.py
│   ├── utils.py
│   ├── security.py
│   ├── middleware.py
│   ├── agents.py
│   ├── memory.py
│   ├── planner.py
│   ├── subagents.py
│   ├── scheduler.py
│   ├── api.py
│   │
│   └── tools/
│       ├── __init__.py
│       ├── calculator.py
│       ├── file_manager.py
│       ├── search.py
│       └── ...
│
├── tests/
│
├── data/
│
├── workspace/
│
├── cli.py
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

*The structure evolves as new modules are implemented.*

---

## Getting Started

### Prerequisites

- Python 3.12 or later.
- Ollama installed and running.
- Git.
- A locally downloaded Ollama model.

### 1. Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd jarvis
```

### 2. Create a virtual environment

```bash
python3.12 -m venv .venv
```

Activate it:

**macOS / Linux**
```bash
source .venv/bin/activate
```

**Windows**
```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Ollama

Start Ollama and download your preferred model.

```bash
ollama serve
```

In another terminal:

```bash
ollama pull llama3.1
```

For embeddings:

```bash
ollama pull nomic-embed-text
```

### 5. Configure environment variables

Create a `.env` file in the project root.

```env
OLLAMA_BASE_URL=http://localhost:11434

JARVIS_MODEL=llama3.1:latest
EMBEDDING_MODEL=nomic-embed-text:latest

TEMPERATURE=0.2
NUM_CTX=8192
NUM_PREDICT=2048
```

Adjust the variable names to match the settings defined in your `app/config.py`.

### 6. Run Jarvis

```bash
python cli.py
```

*The entry point may vary depending on the modules currently implemented.*

---

## Example Interactions

**File management**

```text
You: Create notes/todo.md with three bullet points.

Jarvis: I can create that file. Approval needed.

Action: write_file(...)
Waiting for your decision...
```

**Tool-based reasoning**

```text
You: Calculate 125 multiplied by 48.

Jarvis: 125 × 48 = 6,000.
```

**Workspace operations**

```text
You: List all files in my workspace.

Jarvis: Here are the available files...
```

These examples illustrate intended interaction patterns; available operations depend on the tools currently registered with the agent.

---

## Security and Permissions

Autonomy should not mean unrestricted access to the host machine.

Jarvis is being designed around a permission-based execution model.

| Permission Level | Examples | Execution Policy |
|---|---|---|
| Read-only | Read files, list files, web search | Automatic |
| State modification | Create or overwrite files | Human approval |
| Command execution | Shell commands | Human approval and allow-list |
| Restricted | Arbitrary shell, destructive system operations | Not exposed by default |

Additional security principles:

- Validate file paths before accessing them.
- Restrict file operations to the designated workspace.
- Avoid unrestricted shell execution.
- Treat external web content as untrusted input.
- Keep API keys and credentials outside source control.
- Apply recursion limits and output-size limits.
- Log tool execution and failures.

---

## Development Roadmap

Jarvis is being developed incrementally.

- [x] Local Ollama model integration.
- [x] LangChain model integration.
- [x] Structured tool-calling workflow.
- [x] Initial file-management tool integration.
- [x] Initial approval-based execution workflow.
- [ ] Comprehensive tool registry.
- [ ] Centralized security and permission middleware.
- [ ] Persistent conversational sessions with SQLite.
- [ ] Long-term memory using SQLite and FAISS.
- [ ] Web search and browser automation with Playwright.
- [ ] Planning and multi-step task execution.
- [ ] Specialized sub-agents.
- [ ] Scheduled tasks with APScheduler.
- [ ] FastAPI backend.
- [ ] Optional React frontend.
- [ ] Comprehensive automated testing.
- [ ] Containerized deployment.

---

## Design Philosophy

The project follows a few important engineering principles:

**Local-first:** Prefer locally hosted models and locally controlled data wherever practical.

**Modularity:** Keep agents, tools, memory, configuration and security independent.

**Controlled autonomy:** Allow routine operations to run automatically while requiring human authorization for sensitive actions.

**Extensibility:** Make it straightforward to introduce new tools, models and specialized agents.

**Reliability:** Use validation, error handling, execution limits and persistent state to make agent workflows predictable.

---

## Learning Objectives

Building Jarvis is also an exploration of practical AI engineering concepts:

- LLM integration and inference.
- Function calling and structured outputs.
- ReAct-style agent workflows.
- LangChain and LangGraph.
- Tool design and execution.
- Human-in-the-loop systems.
- Agent memory and vector databases.
- Planning and multi-agent orchestration.
- API development and deployment.
- AI agent security.

---

## References

- [LangChain Documentation](https://docs.langchain.com/)
- [LangGraph Documentation](https://docs.langchain.com/oss/python/langgraph/overview)
- [Ollama Documentation](https://docs.ollama.com/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Playwright for Python](https://playwright.dev/python/)
- [OpenClaw](https://github.com/openclaw/openclaw)

---

## Author

**Built as a hands-on AI Engineering project.**

Jarvis is an ongoing exploration of autonomous AI agents, local LLMs, tool orchestration and safe task execution.

**Status:** Actively evolving 🚀
