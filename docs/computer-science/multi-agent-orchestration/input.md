# 原始输入

> 如何理解多Agent协作，或者多Agent编排机制，或多Agent通信

- 产出时间：2026-08-02
- 调研方式：网络检索（WebSearch + WebFetch）。这是仍在快速演化、且存在真实分歧的领域，数字与协议状态不能凭记忆写
- 补充上下文：无
- 处理方式说明：提问里的三个说法（协作 / 编排机制 / 通信）没有拆成三条，而是并成一条，并在 04 节把它们还原成三个互相独立的维度——拓扑（谁指挥谁）、通信（信息怎么流）、协议（跨厂商说什么话）。混谈这三者正是该话题最常见的困惑来源
- 检索到的一手来源：
  - Anthropic, *How we built our multi-agent research system* —— 正方，90.2% / 15 倍 token / 分派粒度等数据
  - Cognition, *Don't Build Multi-Agents* —— 反方，两条原则与 Flappy Bird 反例
  - Cemri 等, *Why Do Multi-Agent LLM Systems Fail?*（arXiv:2503.13657）—— MAST 失败分类法
  - Linux 基金会 2026-04-09 A2A 一周年公告 —— v1.0、150+ 组织、22000+ star
  - a2a-protocol.org、modelcontextprotocol.io —— 两个协议官方站，已逐一验证可访问
- 未采用的数据：检索中出现「Princeton NLP：单 agent 在 64% 任务上持平或胜出，多 agent 仅 +2.1pp 而成本翻倍」的说法，只见于二手博客转述，未找到一手出处，故未写入正文
- 未采用的数据：MAST 三类失败各占 42% / 37% / 21% 的比例来自二手转述，论文摘要未见，故正文只保留三大类与 14 种模式
