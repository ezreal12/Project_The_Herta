# Project_The_Herta

Last updated: 2026-12-20

Medium의 IT 글을 Selenium으로 수집해 SQLite에 저장하고, Ollama 기반 LLM으로 요약·평가·한국어 번역을 거쳐 HTML 리뷰 문서를 생성하는 Python 프로젝트입니다.

## 주요 기능 / 용도

- **Medium 검색 수집** (`medium_crol.py`, `selenium_utils/scraping.py`)
  - `config/settings.py`의 `KEY_WORDS`(`["RAG","LLM","GraphRAG","KAG","LLM AGENT"]`)로 Medium 검색 페이지를 순회합니다.
  - 최근 31일 범위(`start_date` ~ `end_date`)에서 최대 `target_count = 100`건을 수집하고, `"Show more"` 버튼을 눌러 더 불러옵니다.
  - 각 글의 본문은 `extract_text_from_url`로 `article` 태그 텍스트를 읽어옵니다.
  - 수집 결과는 SQLite `db_file/news_db.sqlite`의 `news_db` 테이블(`title`, `content`, `write_date`, `url` 등)에 저장되며, 같은 제목은 중복 저장하지 않습니다.
  - 쿠키는 `cookies.pkl`에 저장/로드합니다(`selenium_utils/cookies.py`, `config/settings.py`의 `COOKIE_FILE`).

- **리뷰 문서 생성** (`create_review_file.py`)
  - `get_unreviewed_news()`로 `created_review_date IS NULL`인 기사를 조회합니다.
  - `agent/contents_summury_module.py`로 요약하고, `agent/herta_module.py`로 `practicality`(실용성), `accuracy`(정확성), `originality`(독창성) 점수(0~5)와 리뷰를 JSON으로 평가합니다.
  - `agent/translator_agent_module.py`로 요약·리뷰를 한국어로 번역합니다.
  - 결과는 `util/page_util.py`의 `generate_review_html`을 통해 `document_dir/<title>.html`로 저장되고, 처리 로그는 `util/log_util.py`가 `logs/log.txt`에 기록합니다.

- **RAG 유틸리티** (`rag_module.py`)
  - `OllamaEmbeddings`(`snowflake-arctic-embed2:latest`)와 Chroma 벡터 저장소로 텍스트를 `chroma_db`(기본값)에 추가하고 retriever를 생성하는 함수를 제공합니다.
  - `RecursiveCharacterTextSplitter`로 `chunk_size=1000`, `chunk_overlap=100` 분할을 사용합니다.

- **HTML 템플릿 예제** (`test.py`, `util/page_util.py`)
  - Jinja2 기반 리뷰 HTML 템플릿과 샘플 데이터 실행 예시가 들어 있습니다.

## 사용법 / 실행 방법

저장소에는 의존성 정의 파일(`requirements.txt` 등)이 없습니다. 아래 패키지는 코드의 `import`에서 확인되는 항목입니다.

- `selenium` (Chrome WebDriver 사용)
- `langchain`, `langchain_community`, `langchain_core`
- `jinja2`
- `python-dotenv`
- Chroma 벡터 저장소 (`rag_module.py`의 `langchain.vectorstores.Chroma`)
- 외부 서비스: Chrome/ChromeDriver, Ollama 서버(`BASE_URL`, `.env.example` 기본값 `http://localhost:11434`)

코드에서 사용하는 Ollama 모델:

- `gemma2:27b-instruct-q6_K` — 요약, 평가(JSON), 요약 번역
- `gemma2:2b-instruct-fp16` — 평가 리뷰 번역
- `snowflake-arctic-embed2:latest` — `rag_module.py` 임베딩

실행 순서:

```powershell
Copy-Item .env.example .env
# .env 의 BASE_URL 을 사용 중인 Ollama 서버 주소로 설정

python medium_crol.py        # Medium 수집 -> db_file/news_db.sqlite
python create_review_file.py # 미검토 기사 요약/평가/번역 -> document_dir/*.html
```

`rag_module.py`는 자체 `__main__` 예제로 `test_chroma_db`에 샘플 텍스트를 추가·조회할 수 있고, `database/db_manager.py`는 직접 실행 시 `view_database()`를 호출합니다. `test.py`는 `reviews.html`을 생성하는 샘플 스크립트입니다.

## 저장소 구조

```text
Project_The_Herta/
├─ medium_crol.py                 # Medium 검색 수집 실행 진입점
├─ create_review_file.py          # 미검토 기사 요약·평가·번역 및 HTML 생성
├─ rag_module.py                  # Chroma + OllamaEmbeddings RAG 유틸리티
├─ test.py                        # Jinja2 HTML 템플릿 샘플
├─ memo.txt                       # 수집 관련 수동 메모
├─ .env.example                   # 환경변수 예시(BASE_URL, DISCORD_TOKEN)
├─ agent/
│  ├─ contents_summury_module.py  # 요약 체인
│  ├─ herta_module.py             # practicality/accuracy/originality/relevance 평가 체인
│  └─ translator_agent_module.py  # 한국어 번역 체인
├─ config/
│  └─ settings.py                 # COOKIE_FILE, sleep 시간, KEY_WORDS
├─ database/
│  └─ db_manager.py               # SQLite 초기화, 삽입, 미검토 기사 조회
├─ selenium_utils/
│  ├─ driver.py                   # Chrome WebDriver 초기화
│  ├─ cookies.py                  # 쿠키 저장/로드
│  ├─ scraping.py                 # Medium 목록/본문 스크래핑
│  └─ utils.py                    # 랜덤 대기 시간 계산
└─ util/
   ├─ file_util.py                # 파일/객체 저장 등 유틸리티
   ├─ log_util.py                 # logs/log.txt 로깅
   └─ page_util.py                # 리뷰 HTML 생성
```

## 요구사항 / 주의사항

- `.env` 파일은 `.gitignore`에 포함되어 있으므로 커밋하지 마세요. `.env.example`을 복사해 사용합니다.
- `.env.example`에는 `DISCORD_TOKEN` 항목이 있지만, 현재 코드에서 이를 읽는 곳은 없습니다(`BASE_URL`만 `create_review_file.py`, `rag_module.py`에서 사용).
- `create_review_file.py`는 `created_review_date`가 `NULL`인 기사를 매번 조회하지만, 리뷰 생성 후 해당 컬럼을 갱신하는 코드는 없습니다.
- `medium_crol.py`의 `exit()`는 `close_db(conn, cursor)`를 호출하지만 `database/db_manager.py`의 `close_db(conn)`는 인자를 하나만 받습니다.
- `config/settings.py`의 대기 시간은 `BASE_SLEEP_TIME_LOW = 5`, `BASE_SLEEP_TIME_MIDDLE = 7`이며 `selenium_utils/utils.py`가 0.5~1.5초 랜덤값을 더합니다.
- `rag_module.py`의 `__main__` 예제는 `.gitignore`의 `test_*` 패턴과 별개로 `test_chroma_db` 디렉터리를 생성합니다.
- Medium 수집은 쿠키 파일(`cookies.pkl`)이 있으면 로드해 사용하며, 목록/본문 추출은 Medium 페이지의 고정 XPath(`//*[@id="root"]/div/div[3]/div[2]/div/main/div/div/div[2]/div`), `article` 태그, `"Show more"` 버튼 텍스트에 의존합니다. `cookies.pkl`, `db_file/`, `document_dir/`, `logs/`, `chroma_db/`는 `.gitignore` 대상입니다.
