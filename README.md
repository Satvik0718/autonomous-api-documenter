# Autonomous API Documenter

A privacy-first, local AI agent that automatically scans backend codebases and generates formatted Markdown API documentation. 

Built using Python and powered entirely offline by local LLMs via Ollama.

## Features
* **Completely Offline & Private:** Code never leaves your machine.
* **Auto-Scanning:** Recursively searches directories for routing files (supports `.js`, `.py`, `.java`, etc.) while ignoring heavy dependency folders like `node_modules`.
* **Git Integration:** Automatically stages and commits the generated `API_SPECIFICATION.md` if the target folder is a Git repository.

## Usage
Run the agent from the terminal, pointing it at any backend project directory:
`python documenter.py "C:\Path\To\Your\Project"`
