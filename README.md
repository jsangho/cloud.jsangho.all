# jsangho.cloud

개인 포트폴리오(`jsangho.cloud`)와 그 뒤에서 돌아가는 서비스를 한 저장소에 모았다.
백엔드는 허브-스포크 구조의 모듈러 모놀리스이고, 프론트는 Next.js다.

---

## 한눈에 보기

| 구분 | 내용 |
|------|------|
| 🌐 프론트엔드 | Next.js · React · TypeScript · Tailwind · Radix UI → **Vercel** |
| ⚙️ 백엔드 | FastAPI 모듈러 모놀리스 · 앱 6개(허브 1, 스포크 5) → **Oracle Cloud (k3s)** |
| 🔐 인증 | RS256 JWT · JWKS · 카카오 OAuth · 별도 게이트웨이 `auth_main.py` |
| 🗄️ 데이터 | 외부 관리형 Postgres(**Supabase**). 클러스터 안에는 DB를 두지 않는다 |
| 🧪 데모 | `/demos`에 기능 학습용 데모(DeskCue, Clausely)를 모아 둔다 |

---

## 1. 전체 구조

```mermaid
%%{init: {"theme": "neutral"}}%%
flowchart LR
    U(["방문자"]) --> V["jsangho.cloud<br/>Vercel · www/"]
    U --> API["api.jsangho.cloud"]
    U --> AUTH["auth.jsangho.cloud"]

    API --> CF["cloudflared 터널"]
    CF --> BE["backend :8000<br/>main.py"]
    AUTH --> AG["auth :9000<br/>auth_main.py · 미노출"]

    BE --> DB[("Supabase<br/>Postgres")]
    AG --> DB
    BE --> EXT["외부 서비스<br/>Gemini · n8n · S3"]

    V -. "API 호출" .-> API

    classDef paper fill:#EBEDEA,stroke:#D3D7DB,color:#17191C
    classDef ink fill:#17191C,stroke:#17191C,color:#F5F6F4
    classDef accent fill:#F5F6F4,stroke:#2A4FBF,color:#17191C,stroke-width:2px
    class V,API,CF,AUTH,AG,EXT paper
    class BE accent
    class DB ink
```

엔트리포인트는 두 개다. `auth_main.py`(9000)는 외부에 노출하지 않고 인증 요청만 받는다.

---

## 2. 백엔드 앱 구조 — 허브와 스포크

스포크는 허브만 import한다. 스포크끼리 직접 import하면 `lint-imports` 계약에 걸려 커밋이 멈춘다.

```mermaid
%%{init: {"theme": "neutral"}}%%
flowchart TB
    subgraph SPOKE["스포크 · 기능 앱"]
        direction LR
        K["kayfabe<br/>예측 · 랭킹 · 기록"]
        A["admin<br/>페르소나 에이전트"]
        H["heyman<br/>메일 · 알림 · 관리자 전용"]
        L["lion_king<br/>사진 · 구조 템플릿"]
    end

    O{{"ontology<br/>허브 · 공유 커널"}}

    K --> O
    A --> O
    H --> O
    L --> O

    AU["auth<br/>격리 · 누구도 import 불가"]

    classDef paper fill:#EBEDEA,stroke:#D3D7DB,color:#17191C
    classDef accent fill:#F5F6F4,stroke:#2A4FBF,color:#17191C,stroke-width:2px
    classDef iso fill:#F5F6F4,stroke:#17191C,color:#17191C,stroke-dasharray: 4 3
    class K,A,H,L paper
    class O accent
    class AU iso
```

| 앱 | 역할 | API 접두사 | 상태 |
|----|------|-----------|------|
| `ontology` | 허브. 스팸 분류, LLM 라우팅, 공개 소스 수집 | `/api/ontology/*` | 개발 중 |
| `kayfabe` | WWE 예측, 랭킹, 기록, 챔피언 보드, 상점 | `/api` 외 다수 | 운영 |
| `auth` | 인증, 프로필, 카카오 OAuth, JWKS | `/api` · `/auth` | 운영 (격리) |
| `admin` | 페르소나 AI 에이전트, PDF 로더 | `/api/human_resource/*` | 개발 중 |
| `heyman` | n8n 연동 메일·디스코드·텔레그램 (관리자 전용) | `/api/manager/*` | 개발 중 |
| `lion_king` | 사진 보관(촬영 → S3). 새 앱을 만들 때 베끼는 구조 템플릿 | `/api/photos` | 개발 중 |

---

## 3. 요청 한 번의 경로

```mermaid
%%{init: {"theme": "neutral"}}%%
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

## 4. 로컬 개발

```mermaid
%%{init: {"theme": "neutral"}}%%
flowchart LR
    A["코드 수정"] --> B{"백엔드?"}
    B -- 예 --> C["ruff · lint-imports"]
    B -- 아니오 --> D["pnpm lint · type-check"]
    C --> E["k3s-up.sh --no-build"]
    E --> F["rollout restart<br/>deploy/backend"]
    D --> G["pnpm dev"]
    F --> H["로컬 k3s 반영"]
    G --> H
    H --> I["commit · push"]

    classDef paper fill:#EBEDEA,stroke:#D3D7DB,color:#17191C
    classDef accent fill:#F5F6F4,stroke:#2A4FBF,color:#17191C,stroke-width:2px
    class A,B,C,D,E,F,G paper
    class H,I accent
```

| 명령 | 언제 쓰나 |
|------|----------|
| `scripts/k3s-install.sh` | k3s 최초 설치 (한 번) |
| `scripts/k3s-up.sh` | 이미지 빌드 후 적용 |
| `scripts/k3s-up.sh --no-build` | 코드·설정만 바뀌었을 때 |
| `pre-commit run --all-files` | 커밋 전 전체 게이트 |

---

## 5. 브랜치와 배포

```mermaid
%%{init: {"theme": "neutral"}}%%
flowchart LR
    HO["ho<br/>작업 브랜치"] --> MAIN["main<br/>기본 브랜치"]
    HO --> MESSI["messi<br/>미러"]
    HO --> AWS["aws<br/>서버 기준"]

    MAIN --> VER["Vercel 자동 배포<br/>프론트"]
    AWS --> ORA["Oracle 서버<br/>docker compose · 백엔드"]

    classDef paper fill:#EBEDEA,stroke:#D3D7DB,color:#17191C
    classDef accent fill:#F5F6F4,stroke:#2A4FBF,color:#17191C,stroke-width:2px
    class MAIN,MESSI,AWS paper
    class HO accent
    class VER,ORA paper
```

---

## 6. 저장소 구조

```mermaid
%%{init: {"theme": "neutral"}}%%
flowchart TB
    R["jsangho.cloud"] --> W["www/<br/>Next.js 포트폴리오 · 데모"]
    R --> F["fastapi/<br/>apps 6개 · core · Dockerfile"]
    R --> FL["flutter/<br/>Flutter 앱"]
    R --> AM["a2a-mcp/<br/>에이전트 · MCP 실험"]
    R --> K8["k8s/<br/>로컬 k3s 매니페스트"]
    R --> S["scripts/<br/>k3s-up.sh · validate_harness.py"]
    R --> D["deploy/<br/>systemd 유닛"]
    R --> DOC["_docs/<br/>공통 운영 문서"]

    classDef paper fill:#EBEDEA,stroke:#D3D7DB,color:#17191C
    classDef accent fill:#F5F6F4,stroke:#2A4FBF,color:#17191C,stroke-width:2px
    class W,F,FL,AM,K8,S,D,DOC paper
    class R accent
```

---

## 7. 트러블슈팅

프로젝트마다 실제로 부딪힌 문제를 정리했다. 근거는 커밋 메시지와 운영 기록이고, 기록이 없는 프로젝트는 비워 두었다.

```mermaid
%%{init: {"theme": "neutral"}}%%
flowchart LR
    S["운영에서 본 증상"] --> R["실측으로 재현"]
    R --> C["가설을 하나씩 지움"]
    C --> F["최소 변경으로 고침"]
    F --> G["테스트·게이트로 고정"]

    classDef paper fill:#EBEDEA,stroke:#D3D7DB,color:#17191C
    classDef accent fill:#F5F6F4,stroke:#2A4FBF,color:#17191C,stroke-width:2px
    class S,R,C paper
    class F,G accent
```

### 인프라 · 공통

**① 인증 서버가 16시간 내려가 있었다** (2026-08-14)

`auth`가 `Address already in use`를 내며 뜨지 못했다. `auth_net`에서 `auth`는 `172.28.0.2`를 고정으로 쓰는데, `cloudflared`가 IP 지정 없이 떠서 같은 주소를 동적으로 받아 간 것이다. `depends_on`은 기동 순서만 정하므로 이를 막지 못했고, `restart: unless-stopped`로도 빠져나오지 못하는 교착이었다. `cloudflared`에 `172.28.0.3`을 고정해 해결했다. 네트워크 풀 자체를 바꾸는 것보다 손댈 범위가 작았다.

**② Supabase 직접 주소가 닿지 않았다**

`Network is unreachable`이 떴다. 대시보드가 주는 `db.<ref>.supabase.co`는 IPv6 주소만 가지므로, IPv4만 있는 호스트에서는 연결되지 않는다. pooler 주소를 쓰면서 사용자명에 프로젝트 ref를 붙였고, 포트는 **5432(session)** 로 맞췄다. 6543(transaction)은 prepared statement를 지원하지 않아 ORM과 마이그레이션이 깨진다.

**③ WSL2에서 k3s 이미지가 들어가지 않았다**

파드가 `ErrImageNeverPull`로 멈췄다. 그런데 반입 명령은 exit 0으로 끝났다. `ctr images import`에 `-n k8s.io`를 빠뜨리면 이미지가 다른 네임스페이스에 들어가고, 성공 코드는 그대로 나온다. 명령을 `sudo k3s ctr -n k8s.io images import --all-platforms`로 바꾸고, 확인 명령(`images ls | grep jsangho`)을 `_docs/k3s-rules.md`에 적어 두었다.

### kayfabe (WWE 예측 · 기록)

**④ 저장된 값과 읽은 값이 다르게 나왔다**

멀쩡한 예측이 `diverged`로 판정됐다. 확률 1/3처럼 15자리로 떨어지지 않는 값에서 생기는 문제였다. 운영 연결의 `extra_float_digits`가 `0`이면 PostgreSQL은 `double precision`을 유효숫자 15자리 문자열로 내보내고, 그 문자열을 다시 읽으면 원래 double과 달라진다.

처음 넣은 `SET extra_float_digits = 1`은 효과가 없었다. psycopg는 `SET`을 트랜잭션 안에서 실행하고, 연결을 반납할 때 도는 롤백이 그 `SET`을 되돌렸다. 스크립트는 같은 트랜잭션 안에서 값을 읽어 `1`이 보였기 때문에 고쳐졌다고 착각하게 만들었다. 최종 수정은 연결 설정에서 값을 확정하는 것이었고, 확인은 `Depends(get_db)`를 거치는 요청 경로에서 다시 쟀다.

**⑤ 도메인을 옮기자 화면이 비었다**

`kayfabe.jsangho.cloud`에서 API는 200을 주었는데 화면이 비었다. 로그인도 같은 이유로 막혔다. 새 오리진이 CORS 허용 목록에 없어서 브라우저가 응답을 버린 것이다. 서브도메인을 허용 목록에 넣고 `auth_main.py`도 함께 고쳤다. 쿠키 도메인은 이미 `.jsangho.cloud`여서 서브도메인에서 그대로 쓸 수 있었다.

**⑥ 세계 지도에 띠가 가로질렀다**

러시아(추코트카)와 피지가 지도 전체 폭을 가로지르는 띠로 그려졌다. 날짜변경선을 넘는 고리가 경도 +179와 -179를 직선으로 이었기 때문이다. 날짜변경선에서 도형을 자르고 경계(±180)에 점을 넣었다. 폭 500을 넘던 고리 3개가 0개가 됐다.

같은 작업에서 영국이 문제가 됐다. 잉글랜드와 스코틀랜드가 한 도형에 묶여 있어서 데이터 이름으로 선택하면 어느 쪽을 칠할지 알 수 없었다. 선택은 도형 이름으로 쥐게 바꿨다.

**⑦ 모델이 프롬프트 라벨을 답에 그대로 적었다**

모델은 맞는 선택을 했는데 예측이 0건이 됐다. 프롬프트에 붙인 라벨(`- 코드 2 = Mini Vikingo`)을 모델이 값으로 되돌려 보냈고, 대조가 실패하자 그 의견 전체가 버려졌다. 배당이 없는 경기라 대체 경로도 없었다.

우리가 붙인 접두사와 `=` 뒤의 이름만 걷어내도록 고쳤다. 카드에 없는 값이면 여전히 거부한다. 라벨을 만드는 쪽과 되돌리는 쪽이 같은 상수를 쓰도록 묶었다. 한쪽만 바뀌면 복구가 아무 경고 없이 멈추기 때문이다.

**⑧ 외부 API 503에 배치 전체가 날아갔다** (2026-09-28 운영)

넷째 경기에서 `503 high demand`가 났다. 예외가 검증 단계를 뚫고 나가면서, 앞의 세 경기에서 끝낸 작업까지 보고 없이 사라졌다. 허브 호출에 재시도를 넣었고, 한 경기의 장애는 그 경기만 **보류**로 바꿨다. 예비 모델로 넘기지 않은 이유는 여기서는 보류가 안전한 정상 종료이기 때문이다.

### ontology (허브)

**⑨ ARM 이미지에서 `uv sync`가 실패했다**

Oracle A1(aarch64) 이미지에서 `decord`를 설치할 수 없었다. 이 패키지는 x86_64와 Windows 휠만 제공한다. 이미 쓰던 `opencv-python-headless`로 16프레임을 균등하게 뽑도록 옮기고 `decord`를 뺐다. 회귀 테스트 3건을 추가했다.

### heyman (메일 · 알림)

**⑩ 관리자 API가 인증 없이 열려 있었다**

`/api/manager/*` 경로가 로그인 없이 접근됐다. 전 경로를 `RoleChecker(ADMIN)`으로 잠갔고, Next.js 프록시는 검증된 관리자 토큰만 백엔드로 넘기게 했다. 프록시 회귀 테스트는 CI `gates` 워크플로에 넣어서 같은 실수가 다시 나면 자동으로 잡히게 했다.

### lion_king (사진 · 영수증)

**⑪ 영수증 판독 파서가 실물 배치와 맞지 않았다**

실제 영수증 배치에 맞춰 판독 파서를 교정했다(커밋 `becf9b2`). 커밋에 세부 증상이 적혀 있지 않아 여기서는 생략한다.

### admin

기록 없음. 아직 정리하지 않았다.

### www · SUPER-SUB 목업 (Vercel 서버리스)

**⑫ 올린 영상이 25초 뒤 사라졌다**

등록 뒤 리포트가 `VIDEO_NOT_FOUND`를 돌려줬다. 등록은 한 서버리스 인스턴스가 받았고, 다음 요청은 다른 인스턴스로 갔다. 모듈 변수와 `globalThis`는 인스턴스 사이에서 공유되지 않는다. 올린 클립만 **쿠키**에 실어서 모든 인스턴스가 볼 수 있게 했다. 쿠키 상한이 4KB라서 한 행을 일곱 칸짜리 배열로 줄였고, 한 행은 약 130바이트, 최근 다섯 개만 남겼다.

### 포트폴리오 데모 · Clausely (약관 근거 검색)

**⑬ 정답 인용이 틀린 것으로 판정됐다**

PDF에서 뽑은 텍스트에는 띄어쓰기(`의 료급여`)와 HTML 엔티티(`&lt;`)가 원문과 달리 들어 있었다. 비교 전에 엔티티를 풀고 공백을 걷어내도록 바꿨다. 수정 전 결과는 비교용으로 남겨 두었다.

**⑭ 리랭커가 질문마다 70초씩 걸렸다**

큰 리랭커를 빼고 CPU용 mMiniLM을 썼다. 질문당 평균 약 0.6초다.

**⑮ 약관 밖 질문을 유사도 임계값으로 거르지 못했다**

약관 질문의 유사도는 0.87~0.91이고, 약관 밖 질문은 0.83~0.88로 겹친다. 그래서 리랭커 점수로 거르는 방식을 쓰고 있다. 임계값은 아직 검증 중이다.

### DeskCue (행사 제안서 검사)

기록 없음. 아직 정리하지 않았다.

---

## 8. 환경 변수

| 파일 | 용도 | git |
|------|------|-----|
| `fastapi/.env` | 백엔드·인증·pgadmin이 읽는 **단일** env | 제외 |
| `fastapi/.env.example` | 키 목록 템플릿 | 포함 |
| `www/.env.local` | 프론트 `NEXT_PUBLIC_*` | 제외 |

비밀값은 코드나 문서에 적지 않는다.

---

## 9. 실행

```bash
# 백엔드 (로컬 k3s)
scripts/k3s-install.sh      # 최초 1회
scripts/k3s-up.sh           # 빌드 + 적용

# 프론트엔드
cd www && pnpm install && pnpm dev
```

## 10. 검증 게이트

```mermaid
%%{init: {"theme": "neutral"}}%%
flowchart LR
    subgraph BE["백엔드"]
        direction TB
        b1["ruff check --fix"] --> b2["ruff format"] --> b3["lint-imports"]
    end
    subgraph FE["프론트엔드"]
        direction TB
        f1["pnpm lint"] --> f2["pnpm type-check"] --> f3["pnpm format"]
    end
    BE --> P{{"pre-commit"}}
    FE --> P

    classDef paper fill:#EBEDEA,stroke:#D3D7DB,color:#17191C
    classDef accent fill:#F5F6F4,stroke:#2A4FBF,color:#17191C,stroke-width:2px
    class b1,b2,b3,f1,f2,f3 paper
    class P accent
```

---

## 커밋 메시지

Conventional Commits를 쓰고, 제목은 50자 이내 한국어로 적는다.

| 접두사 | 예시 |
|--------|------|
| `feat:` | `feat: 사용자 로그인 기능 추가` |
| `fix:` | `fix: 포트폴리오 연락처 링크 수정` |
| `docs:` | `docs: README에 구조도 추가` |
| `refactor:` | `refactor: 허브 import 정리` |
