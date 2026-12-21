# PrivateAIStack

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a> ·
  <a href="README.es.md">Español</a> ·
  <strong>Português (Brasil)</strong> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.ar.md">العربية</a>
</p>

**Uma pilha de IA local em primeiro lugar: execução controlada de modelos, persistência explícita para RAG, auditabilidade e implantação de desenvolvimento reproduzível.**

> Este documento é um resumo traduzido do [README](README.md) em inglês; em caso de divergência, vale a versão em inglês. Última sincronização: 2026-12-21. Melhorias de falantes nativos são bem-vindas.

Beta · Apache-2.0 · Python 3.11 a 3.13 · Versão mais recente: [![privateaistack](https://img.shields.io/pypi/v/privateaistack.svg?label=privateaistack)](https://pypi.org/project/privateaistack/)

## Visão geral

PrivateAIStack serve para executar fluxos de trabalho governados de agentes de IA em infraestrutura que você controla. Ele combina FastAPI, o Forge do `agentforge-oss`, Ollama, PostgreSQL/pgvector, registros de auditoria portáveis, ferramentas determinísticas de qualidade de código e rastreamento opcional com OpenTelemetry. Por padrão, não usa provedores hospedados nem baixa modelos grandes automaticamente.

Este projeto faz parte do ecossistema [Linux of AI](https://github.com/sekacorn/Linux-of-Ai) e pode ser usado de forma independente. Linux of AI é um projeto independente e não é afiliado, endossado nem patrocinado pela Linux Foundation.

## Recursos

- Serviço FastAPI com Swagger; usa `qwen2.5:3b` via Ollama por padrão
- Guarda os trechos de documentos no PostgreSQL por padrão; se o armazenamento configurado estiver indisponível, a inicialização falha em vez de degradar em silêncio
- Revisa repositórios locais no modo `safe-static` e gera relatórios em Markdown, JSON e no estilo SARIF
- Eventos de auditoria JSONL portáveis; backup, restauração e exportação
- Exporta a base de conhecimento como `agent-memory.v1` (`privateaistack memory export`); um trecho que pareça uma credencial interrompe a exportação
- Reconstrói um armazenamento de vetores com outro modelo de embeddings embutido (`reembed run`) e compara os dois por **concordância de vizinhança** (neighborhood agreement, não qualidade de busca) (`reembed quality`); os limites são definidos por você
- Opcional: envia rastros ao Jaeger pelo OpenTelemetry Collector

## Instalação

```bash
python -m pip install privateaistack
privateaistack --version
```

## Início rápido

```bash
privateaistack init ./privateaistack-deploy
cd privateaistack-deploy
privateaistack config check --directory .
privateaistack up --directory .
privateaistack model pull --directory . --model qwen2.5:3b
privateaistack health --directory .
```

## Limitações

- Não é um modelo de fundação nem isolamento no nível de máquina virtual, e não afirma conformidade regulatória; executar localmente não é automaticamente executar com segurança.
- A revisão safe-static não executa os testes do projeto nem instala dependências, e não prova que o código é seguro.
- A saída de modelos locais pode estar errada e exige revisão humana.
- A autenticação por chave de API é uma única chave compartilhada; não oferece autorização, multilocação nem gestão de identidades.
- Os padrões do Compose são para desenvolvimento; antes da produção, o operador precisa fornecer segredos, política de rede, TLS, retenção, validação de backups e demais controles.

## Segurança

| Aviso | Afetadas | Corrigido em |
|---|---|---|
| [GHSA-mhfj-hqw5-84h5](https://github.com/sekacorn/PrivateAIStack/security/advisories/GHSA-mhfj-hqw5-84h5): configurações de URL aceitavam credenciais e tokens na query string que podiam chegar aos logs INFO | `<= 0.2.0b2` | `0.2.0b3` |

Para relatar uma vulnerabilidade, use **Report a vulnerability** na aba Security (relato privado de vulnerabilidades do GitHub), não uma issue pública. Veja [SECURITY.md](SECURITY.md).

## Documentação completa (em inglês)

Os comandos, a configuração, a API e a lista completa de limitações estão no [README](README.md) em inglês.

## Licença

Distribuído sob a [Apache License 2.0](LICENSE).
