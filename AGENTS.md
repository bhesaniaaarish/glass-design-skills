# Using these skills with any agent

A skill is a folder: `SKILL.md` (YAML front matter with `name` and `description`, then the instructions) plus optional `references/`, `scripts/`, `kit/`, `engine/` and assets.

For an agent without native skill support:
1. Put the `name` and `description` of every `skills/*/SKILL.md` into the agent's project instructions (`AGENTS.md`, `.cursorrules`, `GEMINI.md`, `.github/copilot-instructions.md` or similar).
2. Add one rule: "When a task matches a skill description, read that skill's SKILL.md completely before starting, then follow it, opening the references it names when needed."
3. Run `./install.sh` (or install `package.json` and `requirements.txt` yourself) and `source skills.env`, so the engines the skills call can run.
4. Start with `opaline-studio` for anything that must look designed: its engine makes every format from one JSON file, and `connect/` holds a tool server, a client for any model and a prompt to paste. `agents/` holds the reviewers. `glass-design` is for posters, social art and the first sixteen themes, `doc-studio` to pick a template, and `tech-doc-author` for specifications.
