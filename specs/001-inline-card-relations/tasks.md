# Tasks: 卡片内联关系存储

**Input**: Design documents from `/specs/001-inline-card-relations/`
**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/, quickstart.md

**Tests**: 包含测试任务（spec 与 quickstart 明确要求覆盖验证场景与成功标准）。

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: 为 Markdown 内联存储建立最小公共骨架。

- [X] T001 更新存储路径常量与扩展名约定于 `backend/src/app/config.py`
- [X] T002 新建 Markdown 卡片解析/序列化模块于 `backend/src/app/storage/card_markdown.py`
- [X] T003 [P] 新建迁移测试夹具（legacy json + target markdown）于 `backend/tests/fixtures/cards/`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: 完成所有用户故事共享的核心模型与存储底座。

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [X] T004 扩展卡片聚合模型（内联 comments/links 字段与校验）于 `backend/src/app/models/card.py`
- [X] T005 [P] 扩展链接模型以区分 inbound/outbound 方向与唯一性键于 `backend/src/app/models/link.py`
- [X] T006 重构卡片读写为 `.md` 文件并保持原子写入于 `backend/src/app/storage/cards.py`
- [X] T007 [P] 实现单卡迁移编排器（prepare/validate/commit/rollback）于 `backend/src/app/storage/migrations/cards_to_markdown.py`
- [X] T008 [P] 实现迁移状态记录与幂等恢复日志于 `backend/src/app/storage/migrations/migration_journal.py`
- [X] T009 将迁移模块导出到存储包入口于 `backend/src/app/storage/__init__.py`

**Checkpoint**: Foundation ready - user story implementation can now begin.

---

## Phase 3: User Story 1 - 直接阅读卡片与评论 (Priority: P1) 🎯 MVP

**Goal**: 单个卡片 Markdown 文件可直接展示正文与评论，并保持评论写入规则。

**Independent Test**: 打开任意迁移后的 `data/cards/{id}.md`，可见正文+评论；评论新增/删除后文件内容同步变化；第 51 条评论被拒绝且原数据不变。

### Tests for User Story 1

- [X] T010 [P] [US1] 增加卡片详情返回内联评论的接口测试于 `backend/tests/test_cards.py`
- [X] T011 [P] [US1] 增加评论新增/删除落盘到 Markdown 的集成测试于 `backend/tests/test_comments.py`
- [X] T012 [P] [US1] 增加评论上限 50 条拒绝场景测试于 `backend/tests/test_comments.py`

### Implementation for User Story 1

- [X] T013 [US1] 重构评论存储为卡片内联读写实现于 `backend/src/app/storage/comments.py`
- [X] T014 [US1] 在评论路由中接入上限校验与内联持久化于 `backend/src/app/routers/comments.py`
- [X] T015 [US1] 调整卡片详情组装逻辑从 Markdown 内联结构读取评论于 `backend/src/app/routers/cards.py`
- [X] T016 [US1] 完善 Markdown 评论区块稳定排序与渲染规则于 `backend/src/app/storage/card_markdown.py`

**Checkpoint**: User Story 1 should be fully functional and independently testable.

---

## Phase 4: User Story 2 - 在单文档中查看链接关系 (Priority: P2)

**Goal**: 链接关系以内联方式落在卡片 Markdown，且卡片详情可区分 inbound/outbound。

**Independent Test**: 打开卡片 Markdown 可见链接区；创建/删除链接后区块变化正确；目标卡片不存在时创建被拒绝；卡片详情接口返回一致关系数据。

### Tests for User Story 2

- [X] T017 [P] [US2] 增加链接创建/删除基于内联存储的接口测试于 `backend/tests/test_links.py`
- [X] T018 [P] [US2] 增加禁止悬空链接与重复链接测试于 `backend/tests/test_links.py`
- [X] T019 [P] [US2] 增加卡片详情返回双向链接可区分性的测试于 `backend/tests/test_cards.py`

### Implementation for User Story 2

- [X] T020 [US2] 重构链接存储为每卡内联双向关系持久化于 `backend/src/app/storage/links.py`
- [X] T021 [US2] 更新链接路由校验与冲突语义（404/409/422）于 `backend/src/app/routers/links.py`
- [X] T022 [US2] 更新卡片详情中的链接投影字段（inbound/outbound）于 `backend/src/app/routers/cards.py`
- [X] T023 [US2] 同步前端链接类型与请求响应映射于 `frontend/src/types/index.ts`
- [X] T024 [US2] 更新卡片详情页链接展示分组逻辑于 `frontend/src/components/cards/CardDetail.tsx`

**Checkpoint**: User Stories 1 and 2 both work independently.

---

## Phase 5: User Story 3 - 历史数据一致迁移 (Priority: P3)

**Goal**: 旧 JSON 数据安全迁移到 Markdown，失败单卡回滚、重复执行幂等。

**Independent Test**: 对同一批 legacy 数据重复执行迁移两次，结果一致无重复；注入单卡写入失败后该卡保持迁移前状态，其他卡不受影响。

### Tests for User Story 3

- [X] T025 [P] [US3] 增加迁移前后评论/链接完整性对比测试于 `backend/tests/test_migration.py`
- [X] T026 [P] [US3] 增加单卡失败原子回滚测试于 `backend/tests/test_migration.py`
- [X] T027 [P] [US3] 增加迁移重复执行幂等测试于 `backend/tests/test_migration.py`

### Implementation for User Story 3

- [X] T028 [US3] 实现 legacy cards/comments/links 到 markdown 的单卡迁移流程于 `backend/src/app/storage/migrations/cards_to_markdown.py`
- [X] T029 [US3] 在应用入口接入可控迁移触发开关与执行路径于 `backend/src/app/main.py`
- [X] T030 [US3] 增加迁移结果校验器（计数与关键字段一致性）于 `backend/src/app/storage/migrations/validator.py`
- [X] T031 [US3] 更新卡片删除级联逻辑以兼容内联链接/评论持久化于 `backend/src/app/routers/cards.py`

**Checkpoint**: All user stories independently functional.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: 清理旧路径并完成全局验证。

- [X] T032 [P] 移除旧 comments/links 独立存储残留引用于 `backend/src/app/config.py`
- [X] T033 [P] 清理过时存储实现与导入于 `backend/src/app/storage/comments.py` 和 `backend/src/app/storage/links.py`
- [X] T034 [P] 补充契约一致性回归测试（cards/comments/links）于 `backend/tests/test_cards.py`
- [X] T035 执行并修复后端回归测试失败项于 `backend/tests/`
- [X] T036 更新特性快速验证步骤与验收记录于 `specs/001-inline-card-relations/quickstart.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: 无依赖，可立即开始。
- **Phase 2 (Foundational)**: 依赖 Phase 1，且阻塞所有用户故事。
- **Phase 3 (US1)**: 依赖 Phase 2 完成。
- **Phase 4 (US2)**: 依赖 Phase 2；可在 US1 后顺序推进（推荐）或并行推进。
- **Phase 5 (US3)**: 依赖 Phase 2；建议在 US1/US2 核心读写稳定后执行。
- **Phase 6 (Polish)**: 依赖目标用户故事完成。

### User Story Dependencies

- **US1 (P1)**: 无故事级前置依赖（仅依赖 Foundational）。
- **US2 (P2)**: 仅依赖 Foundational；与 US1 共享卡片详情路径，建议在 US1 后合并。
- **US3 (P3)**: 依赖 Foundational；实现迁移时需复用 US1/US2 的最终存储语义。

### Parallel Opportunities

- Setup: T003 可并行。
- Foundational: T005、T007、T008 可并行。
- US1 tests: T010/T011/T012 可并行。
- US2 tests: T017/T018/T019 可并行。
- US3 tests: T025/T026/T027 可并行。
- Polish: T032/T033/T034 可并行。

---

## Parallel Example: User Story 2

```bash
# 并行编写 US2 测试
Task: "T017 backend/tests/test_links.py"
Task: "T018 backend/tests/test_links.py"
Task: "T019 backend/tests/test_cards.py"

# 并行处理前后端契约适配
Task: "T023 frontend/src/types/index.ts"
Task: "T024 frontend/src/components/cards/CardDetail.tsx"
```

---

## Implementation Strategy

### MVP First (US1 only)

1. 完成 Phase 1 + Phase 2
2. 交付 Phase 3 (US1)
3. 独立验证“单文件可读正文+评论 + 评论上限”

### Incremental Delivery

1. US1（评论可读）
2. US2（链接可读）
3. US3（历史迁移一致性）
4. Polish（清理与回归）

### Suggested MVP Scope

- **MVP = US1 (Phase 3)**，满足核心用户价值：单卡 Markdown 可直接阅读正文与评论。
