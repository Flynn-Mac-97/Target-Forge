# 🔥 Target Forge

> **AI agents can build almost anything—if they know what “done” is supposed to look like.**

Ask an agent to recreate *Call of Duty 4* and it has a world of concrete reference points. Tell it to **“make this UI feel premium”** and the target disappears. The agent can still produce code, but it has nothing reliable to aim at, compare against, or use to decide when the work is genuinely finished.

**Target Forge creates the missing finish line.** It researches the right comparators, extracts only the qualities that matter, protects the original intent, and forges everything into an evidence-backed **End-State Contract** that a builder can implement and an evaluator can actually judge.

### Vague ambition in. A finish line agents can actually hit. 🎯

Target Forge works everywhere you want to build:

- 🤖 a Codex plugin and standalone Codex skill;
- 🧠 a Claude Code skill; and
- 🌐 an uploadable custom skill for Claude on the web.

It uses live research when browsing is available, falls back to grounded local evidence when it is not, labels assumptions clearly, and refuses to fake certainty when the evidence is insufficient. No vibes pretending to be requirements. No arbitrary finish lines. Just a target worth building toward. ⚒️

## ⚡ Install in Codex

### ✨ Recommended: install the plugin

Add this repository as a plugin marketplace:

```text
codex plugin marketplace add Flynn-Mac-97/Target-Forge
```

Restart the ChatGPT desktop app, open the Plugins Directory, choose **Target Forge**, and install it. The repository includes the marketplace catalog and plugin manifest Codex expects.

### 🧩 Alternative: install only the skill

In Codex, ask:

```text
Use $skill-installer to install target-forge from https://github.com/Flynn-Mac-97/Target-Forge/tree/main/skills/target-forge
```

If it does not appear immediately, restart Codex. Invoke it explicitly with `$target-forge`, or describe a matching task and let Codex select it automatically.

## 🧠 Install in Claude

### 🌐 Claude on the web

1. Download `target-forge-claude.zip` from the latest [GitHub release](https://github.com/Flynn-Mac-97/Target-Forge/releases/latest).
2. In Claude, enable **Code execution and file creation** under **Settings → Capabilities**.
3. Open **Customize → Skills**, select **+ → Create skill → Upload a skill**, and upload the ZIP.
4. Enable **Target Forge** in the skills list.

The release ZIP contains a single top-level `target-forge/` folder, which is the layout Claude's uploader expects.

### 💻 Claude Code

Clone the repository, then copy `skills/target-forge` into your personal Claude skills directory:

macOS or Linux:

```bash
git clone --depth 1 https://github.com/Flynn-Mac-97/Target-Forge.git
mkdir -p ~/.claude/skills/target-forge
cp -R Target-Forge/skills/target-forge/. ~/.claude/skills/target-forge/
```

Windows PowerShell:

```powershell
git clone --depth 1 https://github.com/Flynn-Mac-97/Target-Forge.git
New-Item -ItemType Directory -Force "$HOME\.claude\skills\target-forge" | Out-Null
Copy-Item -Recurse -Force "Target-Forge\skills\target-forge\*" "$HOME\.claude\skills\target-forge"
```

For one project only, copy the folder to `.claude/skills/target-forge` inside that project instead.

## 🎯 Use it

Try prompts such as:

```text
Use Target Forge to turn “make this mobile dashboard feel as good as Notion” into a buildable end-state contract.
```

```text
Research suitable comparators and define the finish line for making this onboarding flow feel effortless.
```

```text
Audit these acceptance criteria and strengthen anything subjective or impossible to evaluate.
```

The output includes protected intent, scoped comparators, evidence labels, must-pass outcomes, pass/boundary/fail anchors, feasibility, unknowns, and a falsification condition.

## 🗺️ Repository layout

```text
.codex-plugin/plugin.json          Codex plugin manifest
.agents/plugins/marketplace.json   Codex marketplace catalog
skills/target-forge/               Cross-platform skill package
tools/build_release.py             Reproducible Claude ZIP builder
tools/validate_distribution.py     Package and behavior checks
```

## ✅ Build and validate

Requires Python 3.9 or newer and no third-party Python packages.

```text
python tools/validate_distribution.py
python tools/build_release.py
```

GitHub Actions runs validation on every push and pull request. Tags beginning with `v` publish a release containing the Claude upload ZIP.

## 📚 Source guidance

- [Official OpenAI Codex skill guidance](https://learn.chatgpt.com/docs/build-skills)
- [Official OpenAI plugin packaging guidance](https://developers.openai.com/plugins/build/plugins)
- [Anthropic custom skill packaging guidance](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)
- [Anthropic custom skill upload guidance](https://support.claude.com/en/articles/12512180-use-skills-in-claude)

Only install skills from sources you trust. Review bundled instructions and scripts before enabling them.

---

Built for people who can see what they want before they can fully specify it. ✨
