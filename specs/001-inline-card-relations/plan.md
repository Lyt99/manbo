# Implementation Plan: 卡片内联关系存储

**Branch**: `001-inline-card-relations` | **Date**: 2026-03-18 | **Spec**: `E:/programs/projects/manbo/specs/001-inline-card-relations/spec.md`
**Input**: Feature specification from `E:/programs/projects/manbo/specs/001-inline-card-relations/spec.md`

## Summary

将卡片、评论、链接从分散 JSON 文件迁移为“每卡一个 Markdown 文件”的内联存储模型，保证通用 Markdown 阅读器可直接阅读正文/评论/链接，并满足已澄清约束：双向链接落盘、禁止悬空链接、评论上限 50、单卡迁移原子回滚。

## Technical Context

**Language/Version**: Python 3.12（后端）、TypeScript + React 18（前端）
**Primary Dependencies**: FastAPI、Pydantic v2、现有前端 API 层（fetch 封装）
**Storage**: 文件系统（`data/cards/*.md`）
**Testing**: pytest + FastAPI 测试客户端（后端），前端保持类型与集成校验
**Target Platform**: 本地/服务器文件系统上的 Web 应用（Windows/Linux 兼容）
**Project Type**: Web application（frontend + backend）
**Performance Goals**: 单卡读取/写入保持当前同量级体验；评论/链接渲染对用户“即时可见”
**Constraints**: 单卡评论上限 50；禁止悬空链接；迁移失败必须单卡原子回滚；Markdown 普通阅读器可读
**Scale/Scope**: 现有卡片集合增量迁移，范围聚焦卡片/评论/链接存储与读写路径

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

`E:/programs/projects/manbo/.specify/memory/constitution.md` 当前为占位模板（无可执行原则条目），因此本特性使用仓库既有约束（CLAUDE.md + 现有代码风格）作为门禁基线。

### Pre-Phase 0 Gate Review

- 与规格一致性：PASS（所有 clarifications 已进入 spec）
- 向后兼容策略：PASS（通过迁移与适配层保障旧数据转换）
- 数据完整性策略：PASS（定义单卡原子回滚与校验）
- 可测试性：PASS（成功标准与边界场景可验证）

### Post-Phase 1 Gate Review

- 数据模型完整性：PASS（实体、校验、状态迁移已落地到 data-model.md）
- 外部契约清晰度：PASS（contracts 定义 API/存储约束）
- 落地可操作性：PASS（quickstart 覆盖准备/迁移/验证路径）

## Project Structure

### Documentation (this feature)

```text
specs/001-inline-card-relations/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── markdown-card-contract.md
└── tasks.md
```

### Source Code (repository root)

```text
backend/
├── src/app/
│   ├── models/
│   ├── routers/
│   ├── storage/
│   └── config.py
└── tests/

frontend/
├── src/
│   ├── api/
│   ├── components/
│   └── types/

data/
├── cards/
├── comments/
└── links/
```

**Structure Decision**: 采用现有 Web application 双端结构；本特性主改动集中在 `backend/src/app/storage`, `backend/src/app/routers`, `backend/src/app/models`, `backend/tests`，以及与接口响应形态相关的 `frontend/src/api`、`frontend/src/types`。

## Phase 0: Research Output Summary

- 已确定 Markdown 文档结构：front matter + 正文 + 可见评论区/链接区。
- 已确定迁移策略：单卡事务化迁移（临时文件 + 原子替换 + 校验 + 回滚）。
- 已确定一致性策略：双向链接均落盘；写入时校验目标存在，拒绝悬空链接。
- 已确定可恢复策略：迁移过程记录状态并支持幂等重试。

## Phase 1: Design & Contracts Output Summary

- 数据模型已定义（CardDocument / EmbeddedComment / EmbeddedLink）。
- 契约已定义（Markdown 存储与 API 行为约束）。
- quickstart 已定义（开发与验证流程）。
- Agent context 更新脚本已执行。

## Phase 2 Preview (for /speckit.tasks)

1. 定义并实现 Markdown 卡片读写模型与解析/序列化边界。
2. 重构存储层：评论与链接从独立存储切换到卡片内联存储。
3. 引入迁移器与校验器，确保单卡原子回滚。
4. 调整路由响应组装逻辑，保持前端可用并反映新关系表示。
5. 完善测试：读写、迁移、异常、上限、悬空链接与回滚场景。
6. 清理旧 comments/links 持久化路径与兼容逻辑。

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| None | N/A | N/A |
