# PrivateAIStack

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.pt-BR.md">Português (Brasil)</a> ·
  <a href="README.fr.md">Français</a> ·
  <strong>Deutsch</strong> ·
  <a href="README.ar.md">العربية</a>
</p>

**Ein Local-first-KI-Stack: kontrollierte Modellausführung, explizite RAG-Persistenz, Prüfbarkeit und reproduzierbare Entwicklungsbereitstellung.**

> Dieses Dokument ist eine übersetzte Zusammenfassung der englischen [README](README.md); maßgeblich ist die englische Fassung. Zuletzt abgeglichen: 2026-12-21. Verbesserungen von Muttersprachlern sind willkommen.

Beta · Apache-2.0 · Python 3.11 bis 3.13 · Neueste Version: [![privateaistack](https://img.shields.io/pypi/v/privateaistack.svg?label=privateaistack)](https://pypi.org/project/privateaistack/)

## Überblick

PrivateAIStack dient dazu, gesteuerte KI-Agenten-Workflows auf Infrastruktur unter Ihrer Kontrolle zu betreiben. Es kombiniert FastAPI, Forge aus `agentforge-oss`, Ollama, PostgreSQL/pgvector, portable Audit-Einträge, deterministische Werkzeuge für Codequalität und optionales OpenTelemetry-Tracing. Standardmäßig nutzt es keine gehosteten Provider und lädt keine großen Modelle automatisch herunter.

Dieses Projekt gehört zum Ökosystem [Linux of AI](https://github.com/sekacorn/Linux-of-Ai) und ist auch einzeln nutzbar. Linux of AI ist ein unabhängiges Projekt und steht in keiner Verbindung zur Linux Foundation; es wird von ihr weder unterstützt noch gesponsert.

## Funktionen

- FastAPI-Dienst mit Swagger; nutzt standardmäßig `qwen2.5:3b` über Ollama
- Speichert Dokumentabschnitte standardmäßig dauerhaft in PostgreSQL; ist der konfigurierte Speicher nicht erreichbar, schlägt der Start fehl, statt still schlechter zu werden
- Prüft lokale Repositorys im Modus `safe-static` und erzeugt Berichte in Markdown, JSON und im SARIF-Stil
- Portable JSONL-Audit-Ereignisse; Sicherung, Wiederherstellung und Export
- Exportiert den Wissensspeicher als `agent-memory.v1` (`privateaistack memory export`); ein Abschnitt, der wie ein Zugangsdatum aussieht, stoppt den Export
- Baut einen Vektorspeicher mit einem anderen eingebauten Embedding-Modell neu auf (`reembed run`) und vergleicht beide über **Nachbarschaftsübereinstimmung** (neighborhood agreement, nicht Suchqualität) (`reembed quality`); die Schwellenwerte legen Sie fest
- Optional: Traces über den OpenTelemetry Collector an Jaeger senden

## Installation

```bash
python -m pip install privateaistack
privateaistack --version
```

## Schnellstart

```bash
privateaistack init ./privateaistack-deploy
cd privateaistack-deploy
privateaistack config check --directory .
privateaistack up --directory .
privateaistack model pull --directory . --model qwen2.5:3b
privateaistack health --directory .
```

## Grenzen

- Weder ein Foundation-Modell noch Isolation auf VM-Ebene, und es wird keine Einhaltung von Vorschriften behauptet; lokale Ausführung ist nicht automatisch sichere Ausführung.
- Die safe-static-Prüfung führt keine Projekttests aus, installiert keine Abhängigkeiten und beweist nicht, dass Code sicher ist.
- Ausgaben lokaler Modelle können falsch sein und müssen von Menschen geprüft werden.
- Die API-Schlüssel-Authentifizierung ist ein einziger gemeinsamer Schlüssel; sie bietet keine Autorisierung, Mandantentrennung oder Identitätsverwaltung.
- Die Compose-Vorgaben sind für die Entwicklung gedacht; vor dem Produktivbetrieb muss der Betreiber Geheimnisse, Netzwerkrichtlinien, TLS, Aufbewahrung, Prüfung der Backups und weitere Kontrollen bereitstellen.

## Sicherheit

| Hinweis | Betroffen | Behoben in |
|---|---|---|
| [GHSA-mhfj-hqw5-84h5](https://github.com/sekacorn/PrivateAIStack/security/advisories/GHSA-mhfj-hqw5-84h5): URL-Einstellungen akzeptierten Zugangsdaten und Tokens im Query-String, die in INFO-Logs gelangen konnten | `<= 0.2.0b2` | `0.2.0b3` |

Melden Sie eine Schwachstelle über **Report a vulnerability** im Security-Tab (private Schwachstellenmeldung von GitHub), nicht über ein öffentliches Issue. Siehe [SECURITY.md](SECURITY.md).

## Vollständige Dokumentation (Englisch)

Befehle, Konfiguration, API und die vollständige Liste der Grenzen stehen in der englischen [README](README.md).

## Lizenz

Veröffentlicht unter der [Apache License 2.0](LICENSE).
