<div align="center">

# Luxury Rust

**Автономный адаптивный Agent Skill для 100% Safe Rust: полного переписывания проектов (Zero-Stop), Clean/Hexagonal архитектуры, SoA/SIMD/PGO-оптимизации и опционального GPUI.**

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-111827?style=flat-square)](https://agentskills.io/)
[![Safe Rust](https://img.shields.io/badge/Rust-100%25%20Safe-dea584?style=flat-square&logo=rust&logoColor=white)](assets/lints/lints.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-22a06b?style=flat-square)](LICENSE)

[English README](README.md) &nbsp; / &nbsp; [Установка](#установка) &nbsp; / &nbsp; [Как адаптируется под задачу](#как-адаптируется-под-задачу) &nbsp; / &nbsp; [Что внутри](#что-входит-в-скилл)

</div>

---

## Установка

Через [Skills CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add GofMan5/luxury-rust -g
```

Или вручную (`git clone` в нужные папки скиллов `~/.agents/skills/luxury-rust`, `~/.claude/skills/luxury-rust`, `~/.codex/skills/luxury-rust`, `~/.cursor/skills/luxury-rust`, `~/.gemini/skills/luxury-rust`, `~/.gemini/config/skills/luxury-rust`).

Опционально можно доставить [`migrate-to-rust`](https://github.com/google/skills/tree/main/skills/developers/migrate-to-rust) от Google (но `luxury-rust` полностью автономен и работает без внешних зависимостей):

```bash
npx skills add google/skills --skill migrate-to-rust -g
```

## Как адаптируется под задачу

Никаких жёстких кодовых слов не нужно — формулируй задачу естественно, агент сам поймёт масштаб по запросу и контексту репозитория:

### Полное переписывание проекта (Zero-Stop)
- *«Юзай luxury-rust и перепиши проект на Rust»* → аудит и бейзлайн (`AUDIT_AND_STACK.md`), Clean/Hexagonal `./rust-app` (`domain`/`core`/`app`, `unsafe_code = "forbid"`, fat LTO), перенос тестов, цикл `fmt`/`check`/`test`/`clippy -D warnings`, A/B parity-сверка, LLVM PGO (если доступен `llvm-profdata`), `PORTING.md` и `FINAL_REPORT.md`.
- *«Юзай luxury-rust и перепиши приложение на Rust с нативным десктоп-интерфейсом на GPUI»* → дополнительно поднимает `crates/ui` на `gpui` (`Entity`, `Context`, `Window`, Tailwind-like `div()`, виртуализированные списки), изолированный от `core` типизированными командами и событиями.

### Новое приложение, фичи, оптимизация и ревью в текущем проекте
- *«Юзай luxury-rust: создай быстрый HTTP роутер на hyper и tower»* → работает прямо в нужном проекте без лишних миграционных файлов: подбирает лучшие крейты, соблюдает `#![forbid(unsafe_code)]`, идиоматичный Rust и прогоняет тесты/clippy.
- *«Юзай luxury-rust: оптимизируй этот парсер, убери аллокации»* → замеряет бейзлайн, убирает лишние `.clone()`/аллокации, переводит горячие структуры на SoA/SIMD/zero-copy, проверяет эквивалентность вывода и отчитывается замерами до/после.
- *«Юзай luxury-rust и проверь модуль src/store.rs»* → проводит код-ревью по приоритетам (`Must fix` / `Should fix` / `Consider` / `What's already good`) без самовольного переписывания кода.

### Режим промпт-инженера Rust (`prompt-engine activate`)
- *`prompt-engine activate`* → включает в любом чате режим Prompt Architect без вызова инструментов и выполнения черновика: разбирает ошибки исходника, выдаёт готовый поэтапный промпт в одном блоке кода, таблицу «Было → Стало → Зачем» и компактную сводку прогресса. Выход: `prompt-engine deactivate`.

### Логика по UI (GPUI)
- Если в задаче нужен десктопный GUI / GPUI — строится нативный `crates/ui` на `gpui`.
- Если задача про CLI, сервер, библиотеку, демон или движок — никаких GUI-крейтов не добавляется.

## Что входит в скилл

- Адаптивный роутер [`SKILL.md`](SKILL.md)
- Гайд по лучшим практикам Rust ([`references/best-practices.md`](references/best-practices.md)) + 6 выжимок стандартов (`Rust API Guidelines`, `Effective Rust`, `Rust Design Patterns`, `Microsoft Rust Guidelines`, `Google Rust Style Guide`, `Bevy ECS`)
- Методика поведенческого портирования и A/B сверки ([`references/porting-guide.md`](references/porting-guide.md))
- Методика код-ревью ([`references/review-guide.md`](references/review-guide.md))
- Clean/Hexagonal архитектура, матрица крейтов и архитектура GPUI ([`references/architecture-and-crates.md`](references/architecture-and-crates.md))
- SoA/SIMD и конвейер LLVM PGO ([`references/pgo-and-performance.md`](references/pgo-and-performance.md))
- Развивающийся плейбук промпт-инженера Rust для команды `prompt-engine activate` ([`references/prompt-engine.md`](references/prompt-engine.md))
- Строгие конфиги [`assets/lints/lints.toml`](assets/lints/lints.toml) и [`assets/lints/clippy.toml`](assets/lints/clippy.toml)
- Генератор workspace [`scripts/scaffold_workspace.py`](scripts/scaffold_workspace.py) и валидатор [`scripts/check_skill.py`](scripts/check_skill.py)

## Лицензия

[MIT License](LICENSE) &copy; 2026 GofMan5. Используемые открытые материалы [BeautifulRust](https://github.com/morganlinton/BeautifulRust) также распространяются по лицензии MIT и указаны в [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
