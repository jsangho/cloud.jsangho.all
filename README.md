# jsangho.cloud

개인 포트폴리오(`jsangho.cloud`)와 그 뒤에서 도는 서비스들을 한 저장소에 모은 모노레포입니다.
Wiki + LLM 기반 개인 지식 시스템을 목표로 하고, 백엔드는 **허브-스포크 구조의 모듈러 모놀리스**입니다.

---

## 한눈에 보기

| 구분 | 내용 |
|------|------|
| 🌐 프론트엔드 | Next.js · React · TypeScript · Tailwind · Radix UI → **Vercel** |
| ⚙️ 백엔드 | FastAPI 모듈러 모놀리스 (앱 6개, 허브 1 + 스포크 5) → **Oracle Cloud (k3s)** |
| 🔐 인증 | RS256 JWT · JWKS · 카카오 OAuth · 별도 게이트웨이 `auth_main.py` |
| 🗄️ 데이터 | 외부 관리형 Postgres(**Supabase**) — 클러스터 안에 DB를 두지 않음 |
| 🧪 데모 | `/demos` — 기능을 익히려고 만든 데모 (DeskCue, Clausely 등) |

---

## 1. 전체 구조

```mermaid
flowchart LR
    U([👤 방문자]) --> V["🌐 jsangho.cloud<br/>Vercel · www/"]
    U --> API["🔌 api.jsangho.cloud"]
    U --> AUTH["🔐 auth.jsangho.cloud"]

    API --> CF["☁️ cloudflared 터널"]
    CF --> BE["⚙️ backend :8000<br/>main.py"]
    AUTH --> AG["🔑 auth :9000<br/>auth_main.py (미노출)"]

    BE --> DB[("🗄️ Supabase<br/>Postgres")]
    AG --> DB
    BE --> EXT["🤖 외부 서비스<br/>Gemini · n8n · S3"]

    V -. "API 호출" .-> API

    classDef front fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    classDef back fill:#fef3c7,stroke:#d97706,color:#78350f
    classDef infra fill:#ede9fe,stroke:#7c3aed,color:#4c1d95
    classDef data fill:#dcfce7,stroke:#16a34a,color:#14532d
    class V front
    class BE,AG back
    class CF,AUTH,API infra
    class DB data
```

> 백엔드 엔트리포인트는 두 개입니다. `auth_main.py`(9000)는 외부에 노출하지 않고 인증 요청만 받습니다.

---

## 2. 백엔드 앱 구조 — 허브와 스포크

**스포크는 허브만 import합니다.** 스포크끼리 직접 import하면 `lint-imports`가 막습니다.

```mermaid
flowchart TB
    subgraph SPOKE["🧩 스포크 — 기능 앱"]
        direction LR
        K["kayfabe<br/>예측 · 랭킹 · 기록"]
        A["admin<br/>페르소나 에이전트"]
        H["heyman<br/>메일 · 알림 (관리자)"]
        L["lion_king<br/>사진 보관 · 구조 템플릿"]
    end

    O{{"🎯 ontology<br/>허브 · 공유 커널"}}

    K --> O
    A --> O
    H --> O
    L --> O

    AU["🔐 auth<br/>격리 — 누구도 import 불가"]:::iso

    classDef iso fill:#fee2e2,stroke:#dc2626,color:#7f1d1d,stroke-dasharray: 4 3
    style O fill:#fef9c3,stroke:#ca8a04,color:#713f12
```

### 앱 목록

| 앱 | 역할 | API 접두사 | 상태 |
|----|------|-----------|------|
| 🎯 `ontology` | 허브 · 스팸 분류 · LLM 라우팅 · 공개 소스 수집 | `/api/ontology/*` | 🟡 개발 중 |
| 🏆 `kayfabe` | WWE 예측 · 랭킹 · 기록 · 챔피언 보드 · 상점 | `/api` 외 다수 | 🟢 운영 |
| 🔐 `auth` | 인증 · 프로필 · 카카오 OAuth · JWKS | `/api` · `/auth` | 🟢 운영 (격리) |
| 🤖 `admin` | 페르소나 AI 에이전트 · PDF 로더 | `/api/human_resource/*` | 🟡 개발 중 |
| 📬 `heyman` | n8n 연동 메일·디스코드·텔레그램 (관리자 전용) | `/api/manager/*` | 🟡 개발 중 |
| 📷 `lion_king` | 사진 보관 (촬영 → S3) · **새 앱의 구조 템플릿** | `/api/photos` | 🟡 개발 중 |

---

## 3. 요청 한 번이 지나가는 길

```mermaid
sequenceDiagram
    autonumber
    participant B as 브라우저
    participant W as www (Next.js)
    participant C as cloudflared
    participant S as backend
    participant H as ontology (허브)
    participant D as Supabase

    B->>W: 페이지 요청
    W-->>B: HTML · 정적 자산
    B->>C: api.jsangho.cloud/api/...
    C->>S: 터널 전달
    S->>H: 공유 로직 호출 (스포크 → 허브)
    H-->>S: 결과
    S->>D: 조회 / 저장
    D-->>S: 행
    S-->>B: JSON
```

---

## 4. 로컬 개발 흐름

```mermaid
flowchart LR
    A["📝 코드 수정"] --> B{"백엔드?"}
    B -- 예 --> C["uv run ruff · lint-imports"]
    B -- 아니오 --> D["pnpm lint · type-check"]
    C --> E["scripts/k3s-up.sh --no-build"]
    E --> F["kubectl rollout restart<br/>deploy/backend"]
    D --> G["pnpm dev"]
    F --> H["✅ 로컬 k3s 반영"]
    G --> H
    H --> I["git commit · push"]

    classDef ok fill:#dcfce7,stroke:#16a34a
    class H,I ok
```

| 명령 | 언제 |
|------|------|
| `scripts/k3s-install.sh` | k3s 최초 설치 (한 번) |
| `scripts/k3s-up.sh` | 이미지 빌드 + 적용 |
| `scripts/k3s-up.sh --no-build` | 코드·설정만 바뀐 경우 |
| `pre-commit run --all-files` | 커밋 전 전체 게이트 |

> 상태를 가진 데이터는 로컬에 두지 않습니다. 접속 주소는 `fastapi/.env`가 정합니다.

---

## 5. 브랜치와 배포 흐름

```mermaid
gitGraph
    commit id: "init"
    branch ho
    checkout ho
    commit id: "작업"
    commit id: "작업 2"
    checkout main
    merge ho id: "배포 → Vercel"
    checkout messi
    merge ho id: "미러"
    checkout ho
    branch aws
    commit id: "서버 기준" type: HIGHLIGHT
```

| 브랜치 | 역할 | 배포 |
|--------|------|------|
| 🛠️ `ho` | 작업 브랜치 | — |
| 🌍 `main` | 기본 브랜치 | 프론트 **Vercel** 자동 배포 |
| 🪞 `messi` | `ho` 미러 | — |
| 🖥️ `aws` | 백엔드 서버 기준 | Oracle 서버 `docker compose` |

---

## 6. 저장소 구조

```mermaid
mindmap
  root((jsangho.cloud))
    www/
      Next.js 포트폴리오
      데모 · 케이스 · KAYFABE
    fastapi/
      apps/ 6개 앱
      core/ 공유 커널
      Dockerfile
    flutter/
      Flutter 앱
    a2a-mcp/
      에이전트 · MCP 실험
    k8s/
      로컬 k3s 매니페스트
    scripts/
      k3s-up.sh
      validate_harness.py
    deploy/
      systemd 유닛
    _docs/
      공통 운영 문서
```

---

## 7. 환경 변수

| 파일 | 용도 | git |
|------|------|-----|
| 🔒 `fastapi/.env` | 백엔드·인증·pgadmin이 읽는 **단일** env | ❌ 제외 |
| 📄 `fastapi/.env.example` | 키 목록 템플릿 | ✅ |
| 🔒 `www/.env.local` | 프론트 `NEXT_PUBLIC_*` | ❌ 제외 |

> 비밀값은 코드나 문서에 적지 않습니다.

---

## 8. 실행 방법

```bash
# 백엔드 (로컬 k3s)
scripts/k3s-install.sh      # 최초 1회
scripts/k3s-up.sh           # 빌드 + 적용

# 프론트엔드
cd www && pnpm install && pnpm dev
```

## 9. 검증 게이트

```mermaid
flowchart LR
    subgraph BE["백엔드"]
        direction TB
        b1["ruff check --fix"] --> b2["ruff format"] --> b3["lint-imports"]
    end
    subgraph FE["프론트엔드"]
        direction TB
        f1["pnpm lint"] --> f2["pnpm type-check"] --> f3["pnpm format"]
    end
    BE --> P{{"✅ pre-commit"}}
    FE --> P
```

---

## 커밋 메시지

Conventional Commits, 제목 50자 이내, 한국어.

| 접두사 | 예시 |
|--------|------|
| `feat:` | `feat: 사용자 로그인 기능 추가` |
| `fix:` | `fix: 포트폴리오 연락처 링크 수정` |
| `docs:` | `docs: README에 구조도 추가` |
| `refactor:` | `refactor: 허브 import 정리` |
