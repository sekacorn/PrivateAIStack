# PrivateAIStack

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a> ·
  <strong>Español</strong> ·
  <a href="README.pt-BR.md">Português (Brasil)</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.ar.md">العربية</a>
</p>

**Una pila de IA local primero: ejecución controlada de modelos, persistencia explícita para RAG, auditabilidad y despliegue de desarrollo reproducible.**

> Este documento es un resumen traducido del [README](README.md) en inglés; en caso de diferencia, prevalece la versión en inglés. Última sincronización: 2026-12-21. Se agradecen mejoras de hablantes nativos.

Beta · Apache-2.0 · Python 3.11 a 3.13 · Última versión: [![privateaistack](https://img.shields.io/pypi/v/privateaistack.svg?label=privateaistack)](https://pypi.org/project/privateaistack/)

## Resumen

PrivateAIStack sirve para ejecutar flujos de trabajo gobernados de agentes de IA en infraestructura que tú controlas. Combina FastAPI, Forge de `agentforge-oss`, Ollama, PostgreSQL/pgvector, registros de auditoría portables, herramientas deterministas de calidad de código y trazas opcionales de OpenTelemetry. No usa proveedores alojados por defecto ni descarga modelos grandes automáticamente.

Este proyecto forma parte del ecosistema [Linux of AI](https://github.com/sekacorn/Linux-of-Ai) y se puede usar por separado. Linux of AI es un proyecto independiente y no está afiliado, respaldado ni patrocinado por la Linux Foundation.

## Funciones

- Servicio FastAPI con Swagger; usa `qwen2.5:3b` a través de Ollama por defecto
- Guarda los fragmentos de documentos en PostgreSQL por defecto; si el almacén configurado no está disponible, el arranque falla en lugar de degradarse en silencio
- Revisa repositorios locales en modo `safe-static` y genera informes en Markdown, JSON y estilo SARIF
- Eventos de auditoría JSONL portables; copias de seguridad, restauración y exportación
- Exporta la base de conocimiento como `agent-memory.v1` (`privateaistack memory export`); un fragmento que parezca una credencial detiene la exportación
- Reconstruye un almacén de vectores con otro modelo de embeddings integrado (`reembed run`) y compara ambos por **concordancia de vecindarios** (neighborhood agreement, no calidad de búsqueda) (`reembed quality`); los umbrales los decides tú
- Opcional: envía trazas a Jaeger a través del OpenTelemetry Collector

## Instalación

```bash
python -m pip install privateaistack
privateaistack --version
```

## Inicio rápido

```bash
privateaistack init ./privateaistack-deploy
cd privateaistack-deploy
privateaistack config check --directory .
privateaistack up --directory .
privateaistack model pull --directory . --model qwen2.5:3b
privateaistack health --directory .
```

## Limitaciones

- No es un modelo fundacional ni un aislamiento a nivel de máquina virtual, y no afirma cumplir ninguna normativa; ejecutar en local no es automáticamente ejecutar de forma segura.
- La revisión safe-static no ejecuta las pruebas del proyecto ni instala dependencias, y no demuestra que el código sea seguro.
- La salida de los modelos locales puede ser errónea y requiere revisión humana.
- La autenticación por clave de API es una sola clave compartida; no ofrece autorización, multiinquilino ni gestión de identidades.
- Los valores por defecto de Compose son para desarrollo; antes de producción, el operador debe aportar secretos, política de red, TLS, retención, validación de copias de seguridad y demás controles.

## Seguridad

| Aviso | Afectadas | Corregido en |
|---|---|---|
| [GHSA-mhfj-hqw5-84h5](https://github.com/sekacorn/PrivateAIStack/security/advisories/GHSA-mhfj-hqw5-84h5): la configuración de URL aceptaba credenciales y tokens en la cadena de consulta que podían llegar a los logs INFO | `<= 0.2.0b2` | `0.2.0b3` |

Para informar de una vulnerabilidad, usa **Report a vulnerability** en la pestaña Security (informe privado de vulnerabilidades de GitHub), no un issue público. Consulta [SECURITY.md](SECURITY.md).

## Documentación completa (en inglés)

Los comandos, la configuración, la API y la lista completa de limitaciones están en el [README](README.md) en inglés.

## Licencia

Distribuido bajo la [Apache License 2.0](LICENSE).
