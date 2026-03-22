# Contract: Markdown Card Storage & API Behavior

## Scope

本契约定义“卡片内联关系存储”对后端存储表示与对外 API 行为的一致约束。

## Storage Contract (Card Markdown)

每张卡片使用 `data/cards/{card_id}.md` 存储，文档必须包含：

1. 可解析元数据区（包含 card 基本属性）
2. Markdown 正文区（卡片内容）
3. `## Comments` 区块（可见评论，见下方格式说明）
4. `## Links` 区块（可见关系，需区分 inbound/outbound）

### 评论存储格式

每条评论使用三行表示：

```
<!-- comment id="<uuid>" card_id="<uuid>" author_id="<uuid>" author_name="<昵称>" created_at="<ISO8601>" -->
**<昵称>** · YYYY-MM-DD HH:MM
评论正文内容
```

- 元数据通过 HTML 注释承载（包括 `author_name`）。
- 第二行为可读的作者信息行（`**昵称** · 日期`），Markdown 中直接显示。
- 第三行起为评论正文，解析时自动跳过作者信息行。
- 多条评论之间用空行分隔。
- 无评论时使用 `- (none)` 占位。

### Links 存储格式

每条链接使用两行表示：

```
<!-- link id="<uuid>" card_a_id="<uuid>" card_b_id="<uuid>" creator_id="<uuid>" created_at="<ISO8601>" -->
outbound → <target_card_id>
```

- 元数据通过 HTML 注释承载。
- 第二行为可读的方向行：`outbound → <目标卡片id>` 或 `inbound → <目标卡片id>`。
- 多条链接之间用空行分隔。
- 无链接时使用 `- (none)` 占位。

## Domain Constraints

- 评论上限：50 条/卡片。
- 禁止悬空链接：目标卡片不存在时拒绝。
- 双向关系落盘：每卡内需可见 inbound 与 outbound 关系。
- 单卡迁移原子性：任何失败都不能留下部分迁移结果。

## API Contract Expectations

现有接口路径保持稳定（cards/comments/links），但其底层持久化改为卡片内联文档。

### Required Behavioral Guarantees

- GET 详情接口返回的 comments/links 必须与卡片文档内容一致。
- POST 评论在超限时返回可识别错误并保持原数据不变。
- POST 链接在目标不存在时返回可识别错误并保持原数据不变。
- 删除卡片时级联语义保持一致（关系与评论不残留不一致状态）。

## Error Semantics

- 违反上限/空值/自关联等规则：422（或项目既有等价语义）。
- 目标卡片不存在：404。
- 重复关系：409（与现有行为一致）。

## Compatibility

- 前端调用入口与主要响应结构保持兼容，必要字段变更需同步 `frontend/src/types/index.ts`。
