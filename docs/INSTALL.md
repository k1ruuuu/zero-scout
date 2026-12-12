# Install Zero-Scout Review

[README](../README.md) · [Usage and examples](USAGE.md#use-the-installed-skill)

Install `zero-scout-review` into an agent you already use. The portable skill is a single Markdown file for local source and configuration review, route inventory analysis, and remediation notes from supplied evidence. It runs independently of the optional Python CLI and needs only the agent's local file access.

## Get the skill

Clone Zero-Scout using a GitHub account with repository access if the repository is private. If you are reading this guide on a feature branch, check out the same branch in your clone before continuing.

```bash
git clone https://github.com/k1ruuuu/zero-scout.git
cd zero-scout
zs_review_source="$PWD/integrations/agent-skills/zero-scout-review"
test -f "$zs_review_source/SKILL.md"
```

The following commands use a POSIX shell such as Bash on Linux or macOS, or Bash in WSL. Keep the same terminal open so the source path stays available.

## Choose the installation path

For a project install, change to the root of the workspace you want to review. For a user install, use the home-directory path. Choose one location per host. A single project copy in `.agents/skills` can be shared by hosts that discover that path.

| Agent | Project directory | User directory | Start and invoke |
| --- | --- | --- | --- |
| Claude Code | `.claude/skills` | `$HOME/.claude/skills` | Run `claude`, then type `/zero-scout-review`. [Claude Code docs](https://code.claude.com/docs/en/skills) |
| Codex CLI | `.agents/skills` | `$HOME/.agents/skills` | Run `codex`, then type `$zero-scout-review` or select it from `/skills`. [Codex docs](https://developers.openai.com/codex/skills/) |
| OpenCode | `.opencode/skills` | `$HOME/.config/opencode/skills` | Run `opencode` and mention `@zero-scout-review` in the prompt. [OpenCode docs](https://opencode.ai/docs/skills/) |
| Hermes Agent | `.hermes/skills` | `$HOME/.hermes/skills` | Run `hermes`, then type `/zero-scout-review`. See the project trust step below. [Hermes docs](https://hermesagent.com/docs/user-guide/features/skills/) |
| Google Antigravity | `.agents/skills` | `$HOME/.gemini/config/skills` | Open the workspace in the app or run `agy` for the CLI, then type `/zero-scout-review`. [Antigravity docs](https://antigravity.google/docs/skills/) |
| Gemini CLI | `.gemini/skills` | `$HOME/.gemini/skills` | Run `gemini`. Check `/skills list`, then ask Gemini to use the `zero-scout-review` skill. [Gemini CLI docs](https://geminicli.com/docs/cli/tutorials/skills-getting-started/) |
| GitHub Copilot CLI | `.github/skills` | `$HOME/.copilot/skills` | Run `copilot`, then type `/zero-scout-review`. Check `/skills list` to confirm discovery. [Copilot CLI docs](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills) |

Claude Code is selected in the example below. For another host or a user install, replace the destination on the first line with the directory shown in the table.

```bash
zs_review_destination=".claude/skills"

test -f "$zs_review_source/SKILL.md" &&
  mkdir -p "$zs_review_destination" &&
  cp -Ri "$zs_review_source" "$zs_review_destination/" &&
  test -f "$zs_review_destination/zero-scout-review/SKILL.md"
```

Start a fresh session from the review workspace after copying the skill. To update it, pull the revision you want and repeat the copy. The copy command prompts before replacing the existing file.

- **Hermes Agent** requires project trust for project skills in a Git checkout. After reviewing the repository's skills, run `hermes skills trust` from that checkout and start a new session. For a user-level install with a non-default profile, place the copy under that profile's skills directory. [Hermes project skills](https://hermesagent.com/docs/user-guide/features/skills/#project-local-skills)
- **Gemini CLI** discovers project skills in a trusted workspace. Check the workspace trust setting if the skill is missing from `/skills list`. [Gemini CLI discovery](https://geminicli.com/docs/cli/tutorials/skills-getting-started/)
- **Other Agent Skills hosts** can use the same [skill directory](../integrations/agent-skills/zero-scout-review/) in a directory documented by the host. For hosts that accept a file directly in chat, attach `SKILL.md` and ask the agent to follow it for the files you provide. [Agent Skills specification](https://agentskills.io/specification)

Try the [first-run prompt](USAGE.md#use-the-installed-skill) after installation. See [compatibility notes](COMPATIBILITY.md) for the distinction between documented discovery paths and repository host smoke tests.
