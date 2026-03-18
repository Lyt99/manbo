# Research: 卡片内联关系存储

## Decision 1: 卡片文档采用“front matter + 正文 + 可见关系区块”

- Decision: 每张卡片 `.md` 文件由三部分组成：元数据区（front matter）、正文区、`## Comments` 与 `## Links` 可见区块。
- Rationale: 满足“Markdown 阅读器直接可读”目标，同时保留稳定可解析结构。
- Alternatives considered:
  - 全量关系仅放 metadata：机器可读但阅读器中可见性不足。
  - 关系嵌入 JSON 代码块：可解析性高但人类阅读与编辑体验差。
  - 依赖特定 Markdown 扩展：跨阅读器兼容性差。

## Decision 2: 双向链接落盘且强校验目标存在

- Decision: 单卡中同时维护入链与出链记录；新增/修改链接时强校验目标卡片存在，禁止悬空链接。
- Rationale: 与澄清决策一致，提升单文档关系可读性并降低关系缺失风险。
- Alternatives considered:
  - 只保存出链：实现更简，但不满足“同卡完整可读关系”偏好。
  - 允许悬空链接：会引入阅读误导与数据治理问题。

## Decision 3: 单卡迁移采用事务化文件写入与原子回滚

- Decision: 迁移使用“生成目标内容 → 写临时文件 → 校验重读 → 原子替换”；任一步失败则回滚，保证该卡不落地部分结果。
- Rationale: 直接满足 FR-011/SC-006，降低中断和异常导致的半迁移数据风险。
- Alternatives considered:
  - 直接覆盖写：断电/异常时容易产生损坏或半写入。
  - 全量批次一次性切换：失败恢复粒度过粗，风险面更大。

## Decision 4: 评论数量限制为单卡 50 条并在写入前校验

- Decision: 将评论上限定义为域规则（50），新增评论前执行上限检查，超限拒绝并保持原数据不变。
- Rationale: 约束清晰可测，确保文档可浏览性。
- Alternatives considered:
  - 不设上限：边界不可控。
  - 仅 UI 限制：后端仍可能写入超限数据。

## Decision 5: 迁移与运行期均保持幂等与可重复执行

- Decision: 迁移逻辑按“当前文件状态”判定是否需要处理；已迁移卡片重复运行时不重复追加关系或评论。
- Rationale: 便于中断恢复与多次验证。
- Alternatives considered:
  - 单次脚本假设：失败后人工清理成本高。
