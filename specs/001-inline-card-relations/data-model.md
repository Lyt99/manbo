# Data Model: 卡片内联关系存储

## 1) CardDocument

- Purpose: 单个卡片 Markdown 文件对应的聚合根。
- Identity:
  - `card_id`（全局唯一，沿用现有 card id）
- Core Fields:
  - `title`: 非空文本
  - `body`: Markdown 正文
  - `owner_id`: 卡片所有者
  - `created_at`, `updated_at`: 时间戳
- Embedded Collections:
  - `comments[]`: 内联评论集合（上限 50）
  - `outbound_links[]`: 当前卡片指向其他卡片
  - `inbound_links[]`: 其他卡片指向当前卡片

## 2) EmbeddedComment

- Identity:
  - `comment_id`（在全局或卡内唯一）
- Fields:
  - `author_id`
  - `body`（非空）
  - `created_at`
- Validation Rules:
  - 新增前校验 `len(comments) < 50`
  - 空白评论拒绝

## 3) EmbeddedLink

- Identity:
  - `link_id`
- Fields:
  - `direction`: `outbound` | `inbound`
  - `target_card_id`
  - `creator_id`
  - `created_at`
  - `relation_note`（可选）
- Validation Rules:
  - `target_card_id != self.card_id`
  - 目标卡片必须存在
  - 同向重复关系需拒绝（按业务唯一键）

## Relationships

- CardDocument 1 - N EmbeddedComment
- CardDocument 1 - N EmbeddedLink(outbound)
- CardDocument 1 - N EmbeddedLink(inbound)

## State Transitions

### CardDocument lifecycle
1. `legacy-json` → `migrating` → `markdown-active`
2. 迁移失败：`migrating` → `legacy-json`（回滚）

### Comment lifecycle
1. `created` → `persisted`
2. `persisted` → `deleted`

### Link lifecycle
1. `proposed` → `validated` → `persisted`
2. 若目标不存在：`proposed` → `rejected`

## Migration Consistency Rules

- 单卡迁移原子提交：任一组件写入失败不提交。
- 迁移后读取校验：评论数、链接数、关键字段与迁移源一致。
- 幂等：重复迁移不产生重复评论或重复链接。
