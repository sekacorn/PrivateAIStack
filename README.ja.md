# PrivateAIStack

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <strong>日本語</strong> ·
  <a href="README.ko.md">한국어</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.pt-BR.md">Português (Brasil)</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.ar.md">العربية</a>
</p>

**ローカルファーストの AI スタック：統制されたモデル実行、明示的な RAG の永続化、監査可能性、再現可能な開発用デプロイ。**

> この文書は英語版 [README](README.md) の翻訳による要約です。内容は英語版が優先されます。最終同期日：2026-12-21。ネイティブ話者による改善を歓迎します。

Beta · Apache-2.0 · Python 3.11〜3.13 · 最新版：[![privateaistack](https://img.shields.io/pypi/v/privateaistack.svg?label=privateaistack)](https://pypi.org/project/privateaistack/)

## 概要

PrivateAIStack は、自分で管理するインフラ上で、ガバナンスの効いた AI エージェントのワークフローを動かすためのものです。FastAPI、`agentforge-oss` の Forge、Ollama、PostgreSQL/pgvector、ポータブルな監査記録、決定論的なコード品質ツール、任意の OpenTelemetry トレースを組み合わせています。デフォルトではホスト型プロバイダを使わず、大きなモデルを自動でダウンロードすることもありません。

このプロジェクトは [Linux of AI](https://github.com/sekacorn/Linux-of-Ai) エコシステムの一部で、単独でも利用できます。Linux of AI は独立したオープンソースプロジェクトであり、Linux Foundation との提携・承認・後援の関係はありません。

## 機能

- Swagger 付きの FastAPI サービス。デフォルトで Ollama 経由の `qwen2.5:3b` を使用
- ドキュメントのチャンクはデフォルトで PostgreSQL に永続化。設定したストアが使えないときは、黙って劣化せず起動に失敗します
- ローカルのリポジトリを `safe-static` モードでレビューし、Markdown、JSON、SARIF 形式のレポートを出力
- ポータブルな JSONL 監査イベント。バックアップ、リストア、エクスポート
- ナレッジストアを `agent-memory.v1` としてエクスポート（`privateaistack memory export`）。認証情報らしきチャンクがあるとエクスポートは止まります
- 別の組み込み埋め込みモデルでベクトルストアを再構築し（`reembed run`）、**近傍一致度**（neighborhood agreement。検索品質ではありません）で比較（`reembed quality`）。閾値は利用者が決めます
- 任意：OpenTelemetry Collector 経由で Jaeger にトレースを送信

## インストール

```bash
python -m pip install privateaistack
privateaistack --version
```

## クイックスタート

```bash
privateaistack init ./privateaistack-deploy
cd privateaistack-deploy
privateaistack config check --directory .
privateaistack up --directory .
privateaistack model pull --directory . --model qwen2.5:3b
privateaistack health --directory .
```

## 制限事項

- 基盤モデルでも、VM レベルの隔離でもなく、規制への準拠もうたっていません。ローカルで実行しても、自動的に安全になるわけではありません。
- safe-static レビューはプロジェクトのテスト実行や依存関係のインストールを行わず、コードが安全であることも証明しません。
- ローカルモデルの出力は誤ることがあり、人によるレビューが必要です。
- API キー認証は共有キーによる認証にすぎず、認可、テナント分離、ID 管理は提供しません。
- Compose のデフォルトは開発用です。本番運用の前に、運用者がシークレット、ネットワークポリシー、TLS、保持期間、バックアップ検証などを用意する必要があります。

## セキュリティ

| アドバイザリ | 影響を受けるバージョン | 修正バージョン |
|---|---|---|
| [GHSA-mhfj-hqw5-84h5](https://github.com/sekacorn/PrivateAIStack/security/advisories/GHSA-mhfj-hqw5-84h5): URL 設定が認証情報やクエリ文字列のトークンを受け付け、INFO ログに出る可能性 | `<= 0.2.0b2` | `0.2.0b3` |

脆弱性は Security タブの **Report a vulnerability**（GitHub の非公開脆弱性報告）からご報告ください。公開 issue は使わないでください。詳しくは [SECURITY.md](SECURITY.md) をご覧ください。

## 完全なドキュメント（英語）

コマンド、設定、API、制限事項の全体は英語版 [README](README.md) をご覧ください。

## ライセンス

[Apache License 2.0](LICENSE) で提供されています。
