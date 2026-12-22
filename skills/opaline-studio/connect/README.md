# Use Opaline with any AI

The model writes one JSON file. The engine draws it on your computer. So any model that can write JSON can make these files, and nothing in the engine is tied to one company.

| Where you work | How to connect |
|---|---|
| Claude (app or Claude Code), ChatGPT, and other apps that take Agent Skills | Add the skill zip. `SKILL.md` tells the model the rest |
| Any app that takes MCP servers: Claude Desktop, Cursor, VS Code, Gemini CLI and others | Add `mcp_server.py`, as shown below |
| Any model through its API: Claude, ChatGPT, Gemini, Sarvam, DeepSeek, Mistral, Grok, Groq, Kimi, OpenRouter | `python any_model.py "your brief" --ai sarvam` with your own key |
| A model on your own computer: Ollama, LM Studio, vLLM | `python any_model.py "your brief" --ai local --model name`, or `--url` for another address |
| A chat window with no tools | Paste `prompt.md` and `PAGES.md`, ask for the JSON, save it, then build |

## As a tool server

```json
{"mcpServers": {"opaline": {"command": "python", "args": ["/path/to/connect/mcp_server.py"]}}}
```

It gives three tools: `opaline_guide`, `opaline_example` and `opaline_build`. When the content has a fault, the tool answers in plain words and the model corrects it.

## Through an API

```
export GEMINI_API_KEY=...
python any_model.py "Eight pages for the board on our school kitchen" --ai gemini --model NAME --to pptx,pdf,docx
```

The engine checks the answer. When it cannot draw a page it tells the model why, up to three times. Name the model with `--model`; Claude and Sarvam have one set already. Options of the engine, such as `--look "deep teal" --dark`, can follow.

Your brief goes to the provider that you choose. The files are made on your computer.

## By hand

```
python opaline.py build content.json --to pptx,pdf,docx,xlsx,html,drawio,png --look "deep teal" --dark
```
