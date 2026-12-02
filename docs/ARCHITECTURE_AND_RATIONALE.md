# Architecture and Rationale

## Design Overview

`ste-writer` pairs a linear-time $O(N)$ Rust kernel (`ste-writer-rs`, `#![forbid(unsafe_code)]`) with a 1:1 pure-Python fallback (`ste_writer.rust_core.fallback`).

```
STELinter.audit(text)
  └── rust_core.audit_text_kernel(text, max_words)
        ├── ste-writer-rs --worker (length-prefixed UTF-8 pipe)
        └── fallback.audit_text_fallback()
```

## Key Engineering Decisions

1. **Single-Pass $O(N)$ Markdown Stripper:** Frontmatter (`--- ... ---`) and fenced code blocks (` ``` `) are stripped in one linear pass so code examples and metadata never inflate sentence word counts.
2. **Semicolon Enforcement:** ASD-STE100 forbids semicolons because they encourage compound clauses. Both the Rust and Python engines track `semicolon_count` and `semicolons` explicitly.
3. **CLI Compatibility:** Both `ste-writer audit <file>` and `ste-writer <file>` route to the same parser so documented commands and direct invocations behave identically.
