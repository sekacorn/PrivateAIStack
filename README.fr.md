# PrivateAIStack

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.pt-BR.md">Português (Brasil)</a> ·
  <strong>Français</strong> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.ar.md">العربية</a>
</p>

**Une pile d'IA locale d'abord : exécution contrôlée des modèles, persistance RAG explicite, auditabilité et déploiement de développement reproductible.**

> Ce document est un résumé traduit du [README](README.md) anglais ; en cas de divergence, la version anglaise fait foi. Dernière synchronisation : 2026-12-21. Les améliorations de locuteurs natifs sont les bienvenues.

Beta · Apache-2.0 · Python 3.11 à 3.13 · Dernière version : [![privateaistack](https://img.shields.io/pypi/v/privateaistack.svg?label=privateaistack)](https://pypi.org/project/privateaistack/)

## Présentation

PrivateAIStack sert à exécuter des workflows d'agents d'IA gouvernés sur une infrastructure que vous contrôlez. Il associe FastAPI, Forge (issu d'`agentforge-oss`), Ollama, PostgreSQL/pgvector, des enregistrements d'audit portables, des outils déterministes de qualité de code et un traçage OpenTelemetry optionnel. Par défaut, il n'utilise aucun fournisseur hébergé et ne télécharge pas automatiquement de gros modèles.

Ce projet fait partie de l'écosystème [Linux of AI](https://github.com/sekacorn/Linux-of-Ai) et s'utilise aussi seul. Linux of AI est un projet indépendant, ni affilié à la Linux Foundation, ni approuvé, ni parrainé par elle.

## Fonctionnalités

- Service FastAPI avec Swagger ; utilise `qwen2.5:3b` via Ollama par défaut
- Conserve par défaut les fragments de documents dans PostgreSQL ; si le stockage configuré est indisponible, le démarrage échoue au lieu de se dégrader en silence
- Revue de dépôts locaux en mode `safe-static`, avec des rapports Markdown, JSON et de style SARIF
- Événements d'audit JSONL portables ; sauvegarde, restauration et export
- Export de la base de connaissances au format `agent-memory.v1` (`privateaistack memory export`) ; un fragment qui ressemble à un identifiant bloque l'export
- Reconstruction d'un magasin de vecteurs avec un autre modèle d'embeddings intégré (`reembed run`) et comparaison des deux par **concordance de voisinage** (neighborhood agreement, et non qualité de recherche) (`reembed quality`) ; les seuils sont les vôtres
- En option : envoi des traces vers Jaeger via l'OpenTelemetry Collector

## Installation

```bash
python -m pip install privateaistack
privateaistack --version
```

## Démarrage rapide

```bash
privateaistack init ./privateaistack-deploy
cd privateaistack-deploy
privateaistack config check --directory .
privateaistack up --directory .
privateaistack model pull --directory . --model qwen2.5:3b
privateaistack health --directory .
```

## Limites

- Ce n'est ni un modèle de fondation ni une isolation de niveau machine virtuelle, et aucune conformité réglementaire n'est revendiquée ; exécuter en local ne signifie pas automatiquement exécuter en sécurité.
- La revue safe-static n'exécute pas les tests du projet, n'installe pas de dépendances et ne prouve pas que le code est sûr.
- La sortie des modèles locaux peut être fausse et nécessite une revue humaine.
- L'authentification par clé d'API repose sur une seule clé partagée ; elle ne fournit ni autorisation, ni multi-locataire, ni gestion des identités.
- Les réglages Compose par défaut sont destinés au développement ; avant la production, l'opérateur doit fournir secrets, politique réseau, TLS, rétention, validation des sauvegardes et autres contrôles.

## Sécurité

| Avis | Versions concernées | Corrigé dans |
|---|---|---|
| [GHSA-mhfj-hqw5-84h5](https://github.com/sekacorn/PrivateAIStack/security/advisories/GHSA-mhfj-hqw5-84h5): les paramètres d'URL acceptaient des identifiants et des jetons de chaîne de requête susceptibles d'apparaître dans les journaux INFO | `<= 0.2.0b2` | `0.2.0b3` |

Pour signaler une vulnérabilité, utilisez **Report a vulnerability** dans l'onglet Security (signalement privé de vulnérabilités de GitHub), et non une issue publique. Voir [SECURITY.md](SECURITY.md).

## Documentation complète (en anglais)

Les commandes, la configuration, l'API et la liste complète des limites figurent dans le [README](README.md) anglais.

## Licence

Distribué sous [Apache License 2.0](LICENSE).
