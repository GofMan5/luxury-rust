# Luxury Rust Repository Guide

This repository publishes the **Luxury Rust** (`luxury-rust`) open-source Agent Skill.

## Rules for Contributors and Agents

1. Keep `SKILL.md` focused, token-efficient, and intent-adaptive:
   - **Full Legacy Rewrite / Port:** complete autonomous 4-stage Safe Rust migration pipeline.
   - **Greenfield / In-Place Craft, Optimization & Review:** proportional execution in the active codebase without generating unsolicited migration artifacts.
   - **Opt-In GPUI:** `crates/ui` / `gpui` only when a desktop GUI / GPUI interface is part of the task.
   - **Prompt Architect Mode:** keep `prompt-engine activate` / `prompt-engine deactivate` and distilled Rust prompt patterns maintained in `references/prompt-engine.md` and wired from `SKILL.md`.
2. Preserve third-party attributions in `THIRD_PARTY_NOTICES.md` and `LICENSE`.
3. Never commit build artifacts, `.profdata` / `.profraw`, `target/`, or `__pycache__/`.
4. After any edit, run the full validation and test suite:
   ```bash
   python scripts/check_skill.py .
   python -m unittest discover -s tests -v
   ```
5. Keep relative Markdown links valid and verified; CI rejects broken links, invalid manifests, or failing tests.
