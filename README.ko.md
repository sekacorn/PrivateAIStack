# PrivateAIStack

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.ja.md">日本語</a> ·
  <strong>한국어</strong> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.pt-BR.md">Português (Brasil)</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.ar.md">العربية</a>
</p>

**로컬 우선 AI 스택: 통제된 모델 실행, 명시적인 RAG 영속화, 감사 가능성, 재현 가능한 개발 배포.**

> 이 문서는 영어 [README](README.md)를 번역한 요약본이며, 내용은 영어판이 우선합니다. 마지막 동기화: 2026-12-21. 원어민의 번역 개선을 환영합니다.

Beta · Apache-2.0 · Python 3.11~3.13 · 최신 버전: [![privateaistack](https://img.shields.io/pypi/v/privateaistack.svg?label=privateaistack)](https://pypi.org/project/privateaistack/)

## 개요

PrivateAIStack은 직접 통제하는 인프라에서 거버넌스가 적용된 AI 에이전트 워크플로를 실행하기 위한 스택입니다. FastAPI, `agentforge-oss`의 Forge, Ollama, PostgreSQL/pgvector, 이식 가능한 감사 기록, 결정론적 코드 품질 도구, 선택적 OpenTelemetry 추적을 결합합니다. 기본적으로 호스팅 제공자를 쓰지 않으며 대형 모델을 자동으로 내려받지도 않습니다.

이 프로젝트는 [Linux of AI](https://github.com/sekacorn/Linux-of-Ai) 생태계의 일부이며 단독으로도 사용할 수 있습니다. Linux of AI는 독립 오픈소스 프로젝트로, Linux Foundation과 제휴, 보증, 후원 관계가 없습니다.

## 기능

- Swagger가 포함된 FastAPI 서비스, 기본적으로 Ollama를 통해 `qwen2.5:3b` 사용
- 문서 청크를 기본적으로 PostgreSQL에 영속 저장. 설정된 저장소를 쓸 수 없으면 조용히 저하되지 않고 시작에 실패합니다
- 로컬 저장소를 `safe-static` 모드로 검토하고 Markdown, JSON, SARIF 형식 보고서 생성
- 이식 가능한 JSONL 감사 이벤트, 백업·복원·내보내기
- 지식 저장소를 `agent-memory.v1`로 내보내기(`privateaistack memory export`). 자격 증명처럼 보이는 청크가 있으면 내보내기가 중단됩니다
- 다른 내장 임베딩 모델로 벡터 저장소를 다시 만들고(`reembed run`) **이웃 일치도**(neighborhood agreement, 검색 품질이 아님)로 비교(`reembed quality`). 임계값은 사용자가 정합니다
- 선택 사항: OpenTelemetry Collector를 거쳐 Jaeger로 추적 전송

## 설치

```bash
python -m pip install privateaistack
privateaistack --version
```

## 빠른 시작

```bash
privateaistack init ./privateaistack-deploy
cd privateaistack-deploy
privateaistack config check --directory .
privateaistack up --directory .
privateaistack model pull --directory . --model qwen2.5:3b
privateaistack health --directory .
```

## 한계

- 파운데이션 모델도, VM 수준의 격리도 아니며 규정 준수를 주장하지 않습니다. 로컬에서 실행한다고 자동으로 안전해지지 않습니다.
- safe-static 검토는 프로젝트 테스트를 실행하거나 의존성을 설치하지 않으며, 코드가 안전하다는 것을 증명하지 않습니다.
- 로컬 모델의 출력은 틀릴 수 있으므로 사람의 검토가 필요합니다.
- API 키 인증은 공유 키 인증일 뿐이며 권한 부여, 테넌시, ID 관리를 제공하지 않습니다.
- Compose 기본값은 개발용입니다. 운영 전에 운영자가 비밀 값, 네트워크 정책, TLS, 보존, 백업 검증 등을 갖춰야 합니다.

## 보안

| 권고 | 영향받는 버전 | 수정 버전 |
|---|---|---|
| [GHSA-mhfj-hqw5-84h5](https://github.com/sekacorn/PrivateAIStack/security/advisories/GHSA-mhfj-hqw5-84h5): URL 설정이 자격 증명과 쿼리 문자열 토큰을 허용하여 INFO 로그에 남을 수 있음 | `<= 0.2.0b2` | `0.2.0b3` |

취약점은 Security 탭의 **Report a vulnerability**(GitHub 비공개 취약점 보고)로 알려 주세요. 공개 issue는 사용하지 마세요. 자세한 내용은 [SECURITY.md](SECURITY.md)를 참고하세요.

## 전체 문서 (영어)

명령어, 설정, API, 전체 한계 목록은 영어 [README](README.md)를 참고하세요.

## 라이선스

[Apache License 2.0](LICENSE)을 따릅니다.
