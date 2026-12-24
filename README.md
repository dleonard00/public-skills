# public-skills

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](LICENSE)

A collection of reusable **AI coding-agent skills** — structured Markdown playbooks (`SKILL.md` files) and helper scripts that teach coding agents disciplined, repeatable engineering workflows.

## Available Skills

| Skill | Description |
|---|---|
| **[`hill-climb`](hill-climb/SKILL.md)** | End-to-end multi-round, multi-machine autonomous hill-climbing orchestrator for bare-metal local AI inference engines — preserving lossless output quality, baseline context length, and all input/output modalities while coordinating single-host parallel workers, exclusive multi-host RDMA waves, open-source prep, and standardized performance charts. |

## Installing a Skill

Clone this repository and link or copy any skill folder into your agent's skills directory (for example `.agents/skills/` in a workspace or `~/.agents/skills/` globally):

```bash
git clone https://github.com/dleonard00/public-skills.git

# Project-local install (symlink keeps it automatically up to date)
mkdir -p /path/to/workspace/.agents/skills
ln -s "$(pwd)/public-skills/hill-climb" /path/to/workspace/.agents/skills/hill-climb

# Or global install
mkdir -p "$HOME/.agents/skills"
ln -s "$(pwd)/public-skills/hill-climb" "$HOME/.agents/skills/hill-climb"
```

## Companion Community Skills Referenced

The [`hill-climb`](hill-climb/SKILL.md) skill composes these open-source skills:

- **[Inference Optimisation Skill](https://github.com/sybil-solutions/inference-optimisation-skill)** — Hardware roofline modeling, noise-controlled A/B experiment ledgers, and live qualification gates.
- **[Move 37 Skill](https://github.com/DannyMac180/skills/tree/main/move-37)** *(inspired by [Attention Heads](https://www.attentionheads.ai/move-37))* — First-principles structural reframing once incremental tuning plateaus.
- **Hugging Face CLI (`hf-cli`)** — Downloading and managing model checkpoints from Hugging Face Hub.
- **`tbcp`** — Fast Mac-to-Mac file transfers over native macOS Thunderbolt direct memory transfers (RDMA).

## License

[MIT + NO CLAUDE License (MITNC-1.0)](LICENSE) ([the-shop/mitnc](https://github.com/the-shop/mitnc)).
