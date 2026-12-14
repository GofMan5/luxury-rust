# Contributing to Luxury Rust

Contributions that improve the migration pipeline, Rust guidelines, curated crate matrix, lint rules, or workspace scaffold are welcome.

## Guidelines

1. **Keep rules practical and falsifiable.** Every lint, architecture rule, or performance recommendation should explain *why* and how to verify it automatically where possible.
2. **Preserve dual-mode routing.** Mode A (full rewrite) and Mode B (direct craft/optimize/review) must remain cleanly separated, and GPUI must stay strictly opt-in.
3. **Respect licensing.** All contributions are licensed under the [MIT License](LICENSE). Do not add code or text with incompatible licenses without explicit documentation.
4. **Verify locally before opening a pull request:**
   ```bash
   python scripts/check_skill.py .
   python -m unittest discover -s tests -v
   ```
5. Check that every internal Markdown link resolves cleanly and that `evals/evals.json` trigger checks stay accurate.
