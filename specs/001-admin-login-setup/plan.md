# Implementation Plan: Card Markdown Embedded Relations

**Branch**: `001-admin-login-setup` | **Date**: 2026-03-17 | **Spec**: [spec.md](./spec.md)
**Input**: User request: “修改下当前的存储结构。对于卡片的comments和links关系不要单独放在单独的json文件里维护，而是直接塞进卡片的md里”

## Summary

Refactor card persistence so each card is stored as a Markdown file that embeds both link relationships and comments in card-local metadata, removing standalone `links.json` and per-card `comments/*.json` as authoritative stores. Keep existing API behavior stable where possible, while shifting storage responsibilities to `cards/*.md` read/write logic.

## Technical Context

**Language/Version**: Python 3.12 (backend), TypeScript/React 18 (frontend)
**Primary Dependencies**: FastAPI 0.115, Pydantic v2, existing React/Vite stack
**Storage**: File system; card files in Markdown (`data/cards/*.md`) with embedded metadata for links/comments
**Testing**: pytest (backend API + storage), existing frontend tests for card detail/comment/link flows
**Target Platform**: Local single-node deployment (Windows/macOS/Linux)
**Project Type**: Web application (FastAPI backend + SPA frontend)
**Performance Goals**: Card read/list and detail fetch remain within current UX expectations for ~1,000 cards
**Constraints**: No database; atomic file writes; maintain existing user-facing behavior for links/comments
**Scale/Scope**: Existing card/link/comment domain; storage-layer refactor plus API compatibility validation

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

The constitution file is still a template placeholder (`.specify/memory/constitution.md`) with no enforceable project principles defined. Therefore:

- No explicit constitutional gates are currently enforceable.
- We still apply baseline engineering gates: simplicity, no unnecessary abstractions, backward-compatible API behavior when feasible, and test coverage on changed behavior.

**Gate Result (Pre-Phase 0)**: PASS (no defined constitutional blockers)

## Project Structure

### Documentation (this feature)

```text
specs/001-admin-login-setup/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── card-storage-and-api.md
└── tasks.md
```

### Source Code (repository root)

```text
backend/
├── src/app/
│   ├── models/
│   │   ├── card.py
│   │   ├── link.py
│   │   └── comment.py
│   ├── storage/
│   │   ├── cards.py          # primary source for card+links+comments
│   │   ├── links.py          # refactored adapter over cards storage (or removed)
│   │   └── comments.py       # refactored adapter over cards storage (or removed)
│   └── routers/
│       ├── cards.py
│       ├── links.py
│       └── comments.py
└── tests/
    ├── test_cards.py
    ├── test_links.py
    └── test_comments.py

data/
└── cards/
    └── <card-id>.md          # markdown + embedded metadata
```

**Structure Decision**: Keep current web app structure. Only persistence format and storage-layer ownership change: card files become the single source of truth for card content + links + comments.

## Phase 0: Outline & Research

### Unknowns and research tasks

1. **Markdown embedded metadata format**: choose robust format for links/comments in card files.
2. **Cross-card link consistency**: define authoritative strategy when link appears in two card files.
3. **Migration strategy**: convert existing `cards/*.json`, `links/links.json`, `comments/*.json` into `cards/*.md` safely.
4. **API compatibility boundary**: identify what must remain unchanged for frontend behavior.

### Research outcome requirement

Produce `research.md` with explicit decisions, rationales, and alternatives for all unknowns.

## Phase 1: Design & Contracts

### Design outputs

1. **Data model**: update entity storage schema so `Card` file includes:
   - Markdown body content
   - embedded link records
   - embedded comment records
2. **Contracts**:
   - document API compatibility and any response-field changes in `contracts/card-storage-and-api.md`
3. **Quickstart update**:
   - include storage format notes and migration/validation commands
4. **Agent context update**:
   - run `.specify/scripts/powershell/update-agent-context.ps1 -AgentType claude`

### Post-design constitution re-check

- Still no enforceable constitution gates.
- Simplicity and non-duplication goals are improved (single storage source vs split JSON files).

**Gate Result (Post-Phase 1)**: PASS

## Phase 2: Implementation Planning (High-Level)

1. Define markdown serialization/deserialization in `storage/cards.py`.
2. Implement adapter logic for links/comments endpoints over card-embedded metadata.
3. Implement one-time migration utility/path from old JSON artifacts to `.md` card files.
4. Update tests for storage invariants and API behavior parity.
5. Validate list/detail/link/comment flows against migrated sample data.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| None | N/A | N/A |
