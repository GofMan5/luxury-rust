# Luxury Rust Repository Guide

This repository publishes the **Luxury Rust** (`luxury-rust`) open-source Agent Skill.

## Rules for Contributors and Agents

1. Keep `SKILL.md` focused, token-efficient, and faithful to the dual-mode design:
   - **Mode A (Rewrite):** full autonomous 4-stage Safe Rust migration pipeline.
   - **Mode B (Craft / Optimize / Review):** direct feature, optimization, refactoring, and review workflows without generating unsolicited migration scaffolding.
   - **Conditional GPUI Gate:** UI (`crates/ui` / `gpui`) is strictly opt-in when explicitly requested.
2. Preserve third-party attributions in `THIRD_PARTY_NOTICES.md` and `LICENSE`.
3. Never commit build artifacts, `.profdata` / `.profraw`, `target/`, or `__pycache__/`.
4. After any edit, run the full validation and test suite:
   ```bash
   python scripts/check_skill.py .
   python -m unittest discover -s tests -v
   ```
5. Keep relative Markdown links valid and verified; CI rejects broken links, invalid manifests, or failing tests.
