# Research: Card Markdown Embedded Relations

**Feature**: 001-admin-login-setup
**Date**: 2026-03-17

---

## Decision 1: Metadata container inside Markdown card files

**Decision**: Use **YAML front matter** as the structured metadata container in each card `.md` file.

**Rationale**:
- Mature and reliable parsing in Python.
- Good readability for manual inspection/editing.
- Better line-oriented merge behavior than dense JSON blobs.
- Easy deterministic serialization for idempotent writes.

**Alternatives considered**:
- HTML comment JSON block: harder to read and more brittle extraction.
- Fenced JSON block: parseable, but noisier for manual editing and merge conflicts.

---

## Decision 2: Link consistency model

**Decision**: Keep links as a **global logical graph computed from card files**, while each card file embeds its own relation metadata. Runtime uses a computed index (optionally cached in memory) to serve link/list/detail APIs.

**Rationale**:
- Avoids dual-source drift problems from separate `links.json`.
- Preserves current API behavior where links are queried globally (`/links`, `/graph`, card detail links).
- Simplifies delete-card cleanup: removing the card file naturally removes all incident links in computed graph.

**Alternatives considered**:
- Single-card ownership only (`card_a` owns link): introduces hidden asymmetry and extra scans.
- Duplicate link records on both cards as independent truth: high inconsistency risk.

---

## Decision 3: Comment storage location

**Decision**: Store comments as embedded structured metadata in the owning card `.md` front matter.

**Rationale**:
- Matches user request to avoid separate comment JSON files.
- Keeps card-local discussion context colocated with card content.
- Removes `comments/<card_id>.json` lifecycle complexity.

**Alternatives considered**:
- Keep per-card JSON files: rejected by requirement.
- Hybrid markdown+json mirror: unnecessary duplication and sync risk.

---

## Decision 4: Migration strategy from legacy JSON layout

**Decision**: Use a **manifest-backed two-phase migration**.

**Rationale**:
- Safe, resumable, and idempotent migration path.
- Supports deterministic output and verification before cutover.
- Enables rollback by retaining old JSON artifacts until verification passes.

**Alternatives considered**:
- Big-bang immediate cutover and delete legacy files: high blast radius.
- Lazy migration on read: runtime complexity and weak auditability.

---

## Decision 5: API compatibility scope

**Decision**: Keep cards/links/comments API request/response contracts and status/error semantics unchanged as much as possible; treat storage refactor as internal.

**Rationale**:
- Minimizes frontend impact and regression risk.
- Existing UI depends on enriched fields (`owner_display_name`, `link_count`, `creator_display_name`, `author_display_name`) and `data` envelope.

**Alternatives considered**:
- Redesign APIs to mirror new storage shape directly: larger breaking change not requested.

---

## Decision 6: Embedded metadata schema and deterministic write rules

**Decision**: Define fixed front matter keys and deterministic ordering.

**Rationale**:
- Supports stable diffs and idempotent migration/writes.
- Avoids parser ambiguity.

**Alternatives considered**:
- Flexible, free-form metadata keys: simpler short-term but weak validation and higher drift risk.
