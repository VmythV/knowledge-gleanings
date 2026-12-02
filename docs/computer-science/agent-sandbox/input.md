# 原始输入

> /knowledge-card Agent沙箱。是否是我理解的，用其他方式起一个容器，该容器就为沙箱环境。然后Agent在沙箱环境里面去运行。这个方式可能有别的服务器的Docker容器、K8S的容器、虚拟容器等等。

- 产出时间：2026-12-03
- 调研方式：网络检索（核实 Anthropic `sandbox-runtime` 进程级沙箱架构、`kubernetes-sigs/agent-sandbox` 控制器与 WarmPool 资源设计、`gVisor` 用户态内核、`Firecracker` 微虚拟机与 `Kata Containers` 集成边界）
- 补充上下文：无（用户已在原话中清晰给出自己的心智模型与三种候选载体，直接针对其心智模型做确认与两处关键修正）
- 未采用的数据：无（未采用无法核实一手基准测试条件的二手冷启动或损耗百分比数字，仅保留官方文档明确定义的数量级）
