# Rust Best Practices (Integrated Reference)

Distilled from five Rust style and design guides, with a full digest of each in sibling files:
[rust-api-guidelines.md](rust-api-guidelines.md), [effective-rust.md](effective-rust.md),
[rust-design-patterns.md](rust-design-patterns.md), [microsoft-rust-guidelines.md](microsoft-rust-guidelines.md),
[google-rust-style-guide.md](google-rust-style-guide.md), and [bevy.md](bevy.md).

> **Luxury Rust Safe-Default Override:** By default, Luxury Rust enables `unsafe_code = "forbid"`
> (`#![forbid(unsafe_code)]`) across every workspace crate. Section 8 below applies only if a
> user explicitly authorizes an isolated FFI or hardware-boundary crate.

## 1. Mindset

- **Write Rust-shaped code.** Don't port C++, Java, C#, or Python constructs one-to-one.
  Model errors with `Result`, resources with ownership and `Drop`, polymorphism with
  traits and enums, and nullability with `Option`. Inheritance-flavored tricks (`Deref` to
  a "base" struct, `Manager`/`Factory` types, `throw_if_null` helpers) are smells.
- **Make invalid states unrepresentable.** Push invariants into types: enums instead of
  bool flags and "must be X if Y" comments, newtypes for units and IDs, fallible
  constructors that validate once. Then the compiler enforces what a comment only requests.
- **Application code is not library code.** Library code (anything with external users)
  follows the API-design rules below strictly. Application code should favor simplicity
  and directness: concrete types, `String` or `&str` rather than `impl Into<String>`
  parameters, `anyhow`-style errors, `Vec` return values, no speculative generality.
- **Let the tools do the work.** `rustfmt` owns formatting, `clippy` owns idiom checks, the
  compiler owns memory safety. Spend your attention on design.

## 2. Before Handing Back Code

Run these and fix everything they report:

```bash
cargo fmt --check
cargo clippy --workspace --all-targets --all-features -- -D warnings
cargo test --workspace
cargo doc --workspace --no-deps   # libraries: catches broken doc links and missing docs
```

- Fix a lint rather than silencing it. When a lint is genuinely wrong for one item, use
  `#[expect(clippy::name, reason = "...")]` on the narrowest item. `expect` warns when
  the lint stops firing, so stale suppressions get cleaned up. Use `#[allow]` only in
  generated code or macro output.
- Never put `#![deny(warnings)]` in source: new toolchains add warnings and break the
  build. Enforce warnings-as-errors in CI instead, with `cargo clippy -- -D warnings`.
- Configure lints once in `Cargo.toml` (`[lints]` or `[workspace.lints]`), not with
  scattered crate attributes. Use the bundled [lints.toml](../assets/lints/lints.toml)
  and [clippy.toml](../assets/lints/clippy.toml) (`rust-version` 1.81+ for `#[expect]` lints).

## 3. Ownership and Borrowing

**Prefer unique ownership.** Reach for `Rc`/`Arc` only when shared ownership is part of
the design, and for `RefCell`/`Mutex`/`parking_lot::Mutex` only when interior mutability is.
They are not failures, but they move checking from compile time to run time, so use them on purpose.

**Don't clone to make the borrow checker stop complaining.** A clone that exists only to
end a borrow produces a silent copy whose later changes are lost. Try these first, in order:

1. Extend a temporary with a named `let`, or shorten a borrow with a block.
2. Split a long expression into typed intermediates so the failing step is visible.
3. Move a field out of `&mut self` with `std::mem::take` (needs `Default`),
   `std::mem::replace`, or `Option::take` instead of cloning it.
4. Split a large struct into smaller ones so disjoint fields can be borrowed separately.
   The compiler tracks disjoint field borrows inside one function, but not across
   method calls.
5. Clone small, immutable data deliberately (`Arc::clone(&x)`), and say why if non-obvious.
6. Use indices into an owning `Vec` (or arena), or `Rc<RefCell<_>>` with `Weak` back-pointers,
   as a last resort. Avoid self-referential structs.

```rust
// Move out of a &mut enum without cloning.
fn a_to_b(e: &mut MyEnum) {
    if let MyEnum::A { name, x: 0 } = e {
        *e = MyEnum::B { name: std::mem::take(name) };
    }
}
```

**Accept the most general borrowed type.** `&str` not `&String`, `&[T]` not `&Vec<T>`,
`&T` not `&Box<T>`, `Option<&T>` not `&Option<T>`. Deref coercion then lets callers pass
owned values, borrows, or literals. Where you only read a path, string, or byte buffer,
`impl AsRef<Path>` / `impl AsRef<str>` / `impl AsRef<[u8]>` is fine on parameters (never
on struct fields; store `PathBuf` and `String`). Library code that only iterates should
take `impl IntoIterator<Item = T>`; application code may simply take `&[T]`.

**Take ownership only when you need it, and then take it by value.** If a function stores
or consumes its argument, take `T`, not `&T` plus an internal `.clone()`. If it only
reads, take `&T`; if it mutates in place, `&mut T`. Return multiple values as a tuple or
struct, not through `&mut` out-parameters (reusing a caller-owned buffer, as
`Read::read` does, is the exception).

**Prefer owned data in structs.** A struct holding `&'a T` forces a lifetime onto every
container. Owning a `String` or `Vec<u8>` is usually simpler and rarely the bottleneck.
When a type does carry a lifetime, give it a descriptive name (`'src`, `'conn`); `'_` and
`'a` are fine on simple functions.

**Freeze after setup.** Build with `let mut`, then rebind `let data = data;` so later
code cannot mutate it by accident.

**Keep `Rc`, `Arc`, `Box`, and `RefCell` out of public signatures.** Take `&T`,
`&mut T`, or `T` and let callers decide how to own things. A service that must be shared
implements a cheap `Clone` by wrapping its state in `Arc<Inner>` internally.

## 4. Types and API Design

### Naming

| Item | Case | Notes |
|---|---|---|
| Types, traits, enum variants | `UpperCamelCase` | Acronyms are one word: `Uuid`, `HttpClient` |
| Functions, methods, modules, locals | `snake_case` | |
| Constants, statics | `SCREAMING_SNAKE_CASE` | |
| Type parameters | short, from main bound | `T`, `R: Read`, `W: Write` |
| Lifetimes | short lowercase | descriptive when on a type |

- No `get_` prefix on getters: `fn len(&self)`, `fn name(&self) -> &str`,
  `fn name_mut(&mut self)`. Use bare `get` only when there is one obvious thing to get
  (`Cell::get`). Related: `set_foo(T)`, `take_foo()`, `with_foo(|f| ..)`.
- Conversion prefixes signal cost and ownership: `as_` (free, borrow to borrow), `to_`
  (expensive, borrow to owned or borrow to borrow), `into_` (consumes `self`). Put `mut`
  in type order: `as_mut_slice`, not `as_slice_mut`.
- Constructors: `new` (primary), `with_capacity` / `new_with_foo` (variants), `try_new`
  (fallible), `from_foo` (conversion; pair important ones with a `From` impl). I/O
  resources use domain verbs: `File::open`, `TcpStream::connect`.
- `iter` / `iter_mut` / `into_iter` return types named `Iter` / `IterMut` / `IntoIter`;
  `keys()` returns `Keys`.
- Error types read verb-object-error: `ParseBoolError`, not `BoolParseError`.
- Avoid weasel suffixes `Service`, `Manager`, `Factory`, `Helper`, `Util`. Name the thing
  it is (`Bookings`, `Dispatcher`, `FooBuilder`). Don't repeat the module name in the
  type (`foo::Id`, not `foo::FooId`).
- If you implement `len()`, implement `is_empty()`.
- Feature names are bare: `std`, `serde`, `alloc`, never `use-std` or `no-std`.

### Model the Domain with Types

- **Newtypes** for semantic distinctions: `struct Miles(f64)` and `struct Kilometers(f64)`
  cannot be mixed, where a type alias can. Add `#[repr(transparent)]` when layout matters,
  and derive or forward traits. A newtype encoding an invariant (`Month`) validates in a
  fallible constructor (`TryFrom`, `FromStr`, `try_new`) and never offers an infallible `From`.
- **No `bool` parameters in public or shared signatures.** `report(true)` is unreadable at
  the call site and cannot grow a third mode. Use a two-variant enum
  (`Verbosity::Summary`, `Verbosity::Full`) or two methods (`report()`,
  `report_verbose()`). Only a private helper whose call sites sit a few lines away is exempt.
- **Named fields over tuples**, except single-field newtypes and very local code.
- **`Option` for absence, never sentinels** such as `-1` or `""`. **Data-carrying enums**
  instead of "field X is only meaningful when Y is set".
- **Use the strongest std type:** `PathBuf` / `&Path` for paths, `Duration` for spans,
  `NonZeroU32` internally only (keep plain integers at API boundaries).
- **Independent flags** use the `bitflags` crate; an enum models exactly one choice.

### Derive and Implement the Standard Traits Eagerly

Derive whenever every field supports it: `Debug` (on every public type; hand-write to redact
secrets), `Clone` (except unique resources and key material), `Copy` (only small
bitwise-copyable types), `PartialEq` / `Eq`, `PartialOrd` / `Ord` (never ship `PartialOrd`
without `Ord` when total order exists), `Hash` (consistent with `Eq`), `Default`.
Implement `Display` for readable types (errors, string-like wrappers). Add `#[must_use]`
to pure functions and types whose discarding is a bug.

Implement `From` / `TryFrom`, never `Into` / `TryInto` directly. Prefer `from` / `into`
over lossy `as`. Implement `FromStr` instead of ad-hoc `from_str`, `FromIterator` /
`Extend` on collections, and `IntoIterator` for owned and borrowed forms. Implement
`Deref` only on smart pointers and owning collections, never to fake inheritance.

Don't put derivable trait bounds on struct definitions (`#[derive(Clone)] struct Good<T>`).
Put bounds on the `impl` blocks that need them.

If you hand-write `Ord`, hand-write `PartialEq`, `PartialOrd`, and `Hash` to agree with it.

### Constructors, Builders, Defaults

- Provide `new()` even when `Default` exists, and make them agree.
- Up to two optional parameters: inherent constructors (`new`, `with_a`, `with_b`).
  Beyond that, or when construction validates or has side effects, add `Foo::builder()` ->
  `FooBuilder` with field-named infallible setters (`timeout(d)`) and `build() -> Result<Foo, Error>`.
- Group four or more loose arguments into semantic domain types (`Deposit::new(account, amount)`).

### Visibility and Evolution

- Private by default. Widen to `pub(crate)` or `pub(super)` before `pub`.
- Mark public enums and public-field structs crossing crate boundaries `#[non_exhaustive]`.
- Seal traits you don't want implemented downstream via a `private::Sealed` supertrait.
- Library code returns iterators (`impl Iterator<Item = T>` or named newtype), not a `Vec` collected solely to return.
- Expose each public item at one path; feature-gate `serde` impls behind `serde`.
- Don't expose `ErrorKind` enums or details locking in private failure modes unless callers act on them.

### Traits and Generics

- Define a trait only for generic programming (`T: Trait`, `impl Trait`, `dyn Trait`) or
  extension traits (`FooExt`), never merely to organize code. Put core logic in inherent
  methods and forward trait impls to them.
- Prefer, in order: concrete types; generics; `dyn Trait` wrapped in a struct (`struct DynStore(Arc<dyn Store>)`).
- Keep required trait methods minimal with default methods for everything derivable.
- Reach for `macro_rules!` only when functions, generics, and traits cannot do the job; avoid changing types' kinds or function signatures via macros.

## 5. Errors and Panics

| Situation | Use |
|---|---|
| Absence is normal (`first()`, `checked_add`) | `Option<T>` |
| Caller may need to know what failed | `Result<T, E>` |
| Internal bug / violated invariant | `panic!` / `assert!` / `expect("why")` |

- **Panics are not exceptions.** Never use one for bad input or `catch_unwind` for control flow
  (recall `panic = "abort"` disables unwinding completely!).
- Every intentional panic carries context: `assert!(buf.len() >= HEADER, "buffer too small: {} bytes", buf.len())`,
  `expect("config loaded before workers start")`. Never use bare `unwrap()` in production paths.
- Pattern-match (`let Some(v) = opt else { ... };`), never `if opt.is_some() { opt.unwrap() }`.
- **Library / `domain` error types:** `thiserror` enum implementing `std::error::Error + Debug + Display + Send + Sync + 'static`, lowercase concise `Display` messages without trailing punctuation, never `anyhow::Error` or `String` in public library APIs.
- **Application (`crates/app`) error handling:** `anyhow` or `eyre` with `.context(...)`.
- **Destructors never fail, panic, or block:** expose `close(self) -> Result<()>` for fallible teardown.
- Document `# Errors` and `# Panics` on public functions.

## 6. Everyday Idioms

- Prefer iterators for crisp pipelines; keep explicit `for` loops when bodies are complex or need early returns.
- Use `format!` / `write!` with inline args (`format!("{name}: {count}")`), never `+` concatenation; reuse buffers via `write!` on hot paths.
- Annotate `.collect()`, `.parse()`, `.into()` with `let x: Vec<u32> = ...` rather than turbofish when clearer.
- Bind drop guards (`let _guard = ...;`), never `let _ = ...;`.
- One `use` per module path (`use foo::bar::{Bar, Baz};`); qualify free functions by module (`mem::take`, `fs::read`). No globs outside `use super::*` in tests, local `use Enum::*`, or framework preludes (`bevy::prelude::*`).
- Replace magic numbers with documented `const`s.
- Structured logging via `tracing` (`tracing::info!`, `tracing::warn!`), never `println!` / `dbg!` in libraries.

## 7. Concurrency and Async

- Pin `Send` (and `Sync` where shared) on public async types with a compile-time `const _: () = { ... }` assertion. Never hold `Rc` or `RefCell` across `.await`.
- Prefer message passing (`flume`, `tokio::sync`) over shared locks. Under a lock: keep scopes tiny, never hold across `.await`, never invoke user closures, never return a `MutexGuard` publicly.
- Yield or offload CPU-heavy work inside async tasks via `tokio::task::spawn_blocking` or `rayon` pools (`tokio::task::yield_now().await` for cooperative chunks).
- Library crates take executors/channels or `impl Read`/`AsyncRead` instead of spawning raw threads or hardcoding a runtime.

## 8. Unsafe and FFI (Only When Explicitly Authorized)

Luxury Rust enforces `#![forbid(unsafe_code)]` (`unsafe_code = "forbid"`). Only if the user explicitly mandates FFI or a verified low-level crate:
- Isolate all `unsafe` inside a tiny boundary module/crate (`foo-sys`); keep business logic 100% safe.
- Every `unsafe` block needs a `// SAFETY:` comment; every `unsafe fn` needs `# Safety` docs; enable `unsafe_op_in_unsafe_fn` and `multiple_unsafe_ops_per_block`.
- Never use `transmute` to cast enums/lifetimes or `unsafe impl Send`/`Sync` to silence errors. Verify with Miri and fuzzing.

## 9. Crates, Modules, Dependencies

- Flat `crates/` workspace (`domain`, `core`, optional `ui`, `app`). Share dependency versions and lints via `[workspace.dependencies]` and `[workspace.lints]`.
- Leaf modules named after their main item (`foo.rs` for `Foo`); non-leaf modules hold only `mod` and individual `pub use` re-exports. Group by domain capability (`account`, `network`), not kind (`traits`, `errors`).
- Audit dependencies: `cargo tree --duplicates`, `cargo deny`, `cargo audit`. Use version ranges (`"1.4"`), never `"*"` or pinned `"="`. Commit `Cargo.lock` for binaries.
- Additive bare features (`std`, `serde`, `test-util`), never `no-std` or `use-serde`.
- No `ctor`-style pre-`main` initialization and no unstable nightly features on stable toolchains.

## 10. Documentation, Tests, and Pre-Handoff Checklist

- `///` on every public item and `//!` at every module/crate root, opening with a single ~15-word summary sentence; sections in order: `# Examples`, `# Errors`, `# Panics`, `# Safety`.
- Doc examples use `?` with hidden `# fn main()`, never `unwrap()`.
- Unit tests in `#[cfg(test)] mod tests`, integration tests in `tests/`, property tests with `proptest`, benchmarks with `criterion` or `divan`, fuzzing with `cargo fuzz`.
- Assertions include context: `assert_eq!(got, want, "input {input:?}")`.
- Final check: `cargo fmt --check`, `cargo clippy --workspace --all-targets -- -D warnings`, `cargo test --workspace` all green with zero warnings and zero stubs.
