# PrivateAIStack

<p align="center">
  <a href="README.md">English</a> ·
  <strong>简体中文</strong> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.pt-BR.md">Português (Brasil)</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.ar.md">العربية</a>
</p>

**本地优先的 AI 技术栈：受控的模型执行、明确的 RAG 持久化、可审计性和可复现的开发部署。**

> 本文是英文 [README](README.md) 的翻译摘要，内容以英文版为准。最后同步：2026-12-21。欢迎母语使用者改进译文。

Beta 版 · Apache-2.0 · Python 3.11–3.13 · 最新版本：[![privateaistack](https://img.shields.io/pypi/v/privateaistack.svg?label=privateaistack)](https://pypi.org/project/privateaistack/)

## 概述

PrivateAIStack 用于在你自己控制的基础设施上运行受治理的 AI 智能体工作流。它组合了 FastAPI、`agentforge-oss` 中的 Forge、Ollama、PostgreSQL/pgvector、可移植的审计记录、确定性的代码质量工具，以及可选的 OpenTelemetry 追踪。默认不使用托管提供者，也不会自动下载大模型。

本项目是 [Linux of AI](https://github.com/sekacorn/Linux-of-Ai) 生态的一部分，可独立使用。Linux of AI 是独立的开源项目，与 Linux 基金会没有任何隶属、认可或赞助关系。

## 功能

- 带 Swagger 的 FastAPI 服务；默认通过 Ollama 使用 `qwen2.5:3b`
- 默认用 PostgreSQL 持久保存文档分块；配置的存储不可用时启动会失败，而不是悄悄降级
- 以 `safe-static` 模式审查本地代码仓库，生成 Markdown、JSON 和 SARIF 风格的报告
- 可移植的 JSONL 审计事件；备份、恢复和导出
- 把知识库导出为 `agent-memory.v1`（`privateaistack memory export`）；看起来像凭据的分块会阻止导出
- 用另一个内置嵌入模型重建向量库（`reembed run`），并以**邻域一致性**（neighborhood agreement，而非搜索质量）比较两者（`reembed quality`），阈值由你决定
- 可选：通过 OpenTelemetry Collector 将追踪发送到 Jaeger

## 安装

```bash
python -m pip install privateaistack
privateaistack --version
```

## 快速开始

```bash
privateaistack init ./privateaistack-deploy
cd privateaistack-deploy
privateaistack config check --directory .
privateaistack up --directory .
privateaistack model pull --directory . --model qwen2.5:3b
privateaistack health --directory .
```

## 局限与边界

- 不是基础模型，不是虚拟机级隔离，也不声称符合任何法规；本地执行不等于自动安全的执行。
- safe-static 审查不会运行项目测试或安装依赖，也不能证明代码是安全的。
- 本地模型的输出可能出错，需要人工审查。
- API 密钥认证只是一个共享密钥，不提供授权、多租户或身份管理。
- Compose 默认配置面向开发；投入生产前，运维方必须提供密钥、网络策略、TLS、保留与备份验证等控制。

## 安全

| 公告 | 受影响版本 | 修复版本 |
|---|---|---|
| [GHSA-mhfj-hqw5-84h5](https://github.com/sekacorn/PrivateAIStack/security/advisories/GHSA-mhfj-hqw5-84h5): URL 配置接受凭据和查询字符串中的令牌，可能出现在 INFO 日志中 | `<= 0.2.0b2` | `0.2.0b3` |

报告漏洞：请在 Security 标签页使用 **Report a vulnerability**（GitHub 私密漏洞报告），不要提交公开 issue。详见 [SECURITY.md](SECURITY.md)。

## 完整文档（英文）

命令、配置、API 和全部局限说明请见英文 [README](README.md)。

## 许可证

本项目采用 [Apache License 2.0](LICENSE)。
