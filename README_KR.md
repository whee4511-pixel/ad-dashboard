# 📊 광고 대시보드 완벽 가이드

노션과 구글 스프레드시트의 데이터를 하나의 웹 대시보드로 통합하는 시스템입니다.

## 📋 목차

1. [시작하기 전에](#시작하기-전에)
2. [1단계: 프로젝트 설치](#1단계-프로젝트-설치)
3. [2단계: 노션 API 설정](#2단계-노션-api-설정)
4. [3단계: 구글 시트 API 설정](#3단계-구글-시트-api-설정)
5. [4단계: 환경 변수 설정](#4단계-환경-변수-설정)
6. [5단계: 대시보드 실행](#5단계-대시보드-실행)
7. [문제 해결](#문제-해결)

---

## 🎯 시작하기 전에

### 준비물 체크리스트

- ✅ Python 3.14.3 설치 완료
- ✅ Node.js v24.13.0 설치 완료 (선택사항)
- ✅ Git 설치 완료
- ✅ 노션 계정
- ✅ 구글 계정
- ✅ 인터넷 연결

### 프로젝트 구조

```
ad-dashboard/
├── dashboard.py              # 메인 대시보드 코드
├── fetch_data.py            # 데이터 수집 코드
├── utils.py                 # 유틸리티 함수
├── requirements.txt         # 필요한 라이브러리 목록
├── .env                     # 환경 변수 (직접 생성)
├── .env.example            # 환경 변수 예시
├── credentials.json        # 구글 API 인증 (직접 생성)
└── README_KR.md           # 이 파일
```

---

## 📦 1단계: 프로젝트 설치

### 1.1 명령 프롬프트(CMD) 열기

1. 키보드에서 `Windows 키 + R` 누르기
2. `cmd` 입력하고 Enter
3. 검은색 창이 열립니다 (이것이 명령 프롬프트입니다)

### 1.2 프로젝트 폴더로 이동

명령 프롬프트에 다음 명령어를 **한 줄씩** 입력하고 Enter:

```bash
cd C:\Users\samsung\Desktop\ad-dashboard
```

### 1.3 Python 버전 확인

```bash
python --version
```

**기대 결과**: `Python 3.14.3` 또는 유사한 버전이 표시되어야 합니다.

만약 에러가 발생하면:
- Python이 제대로 설치되지 않았을 수 있습니다
- PATH 환경 변수 설정이 필요할 수 있습니다

### 1.4 필요한 라이브러리 설치

다음 명령어를 입력하고 Enter (설치에 2-3분 소요):

```bash
pip install -r requirements.txt
```

**설치되는 라이브러리:**
- `streamlit`: 웹 대시보드 프레임워크
- `notion-client`: 노션 API 연동
- `gspread`: 구글 시트 API 연동
- `pandas`: 데이터 처리
- `plotly`: 그래프 시각화
- 기타 필요한 라이브러리들

**기대 결과**: 많은 텍스트가 스크롤되고 마지막에 "Successfully installed..." 메시지가 표시됩니다.

**에러 발생 시:**

```bash
# pip를 최신 버전으로 업그레이드
python -m pip install --upgrade pip

# 다시 설치 시도
pip install -r requirements.txt
```

---

## 🔑 2단계: 노션 API 설정

### 2.1 노션 통합(Integration) 만들기

1. **노션 통합 페이지 접속**
   - 브라우저에서 https://www.notion.so/my-integrations 접속
   - 노션 계정으로 로그인

2. **새 통합 만들기**
   - `+ New integration` 버튼 클릭
   - 이름: `광고 대시보드` (원하는 이름 입력)
   - 연결된 워크스페이스: 사용 중인 워크스페이스 선택
   - `Submit` 버튼 클릭

3. **API 키 복사**
   - `Internal Integration Token` 항목 찾기
   - `Show` 버튼 클릭하여 토큰 표시
   - 토큰 전체를 복사 (예: `secret_xxxxxxxxxxxxxxxxxxxxx`)
   - ⚠️ **중요**: 이 토큰은 절대 다른 사람과 공유하지 마세요!

### 2.2 노션 데이터베이스에 통합 연결

1. **노션에서 데이터베이스 열기**
   - 광고주 구독료가 있는 노션 페이지로 이동

2. **통합 연결하기**
   - 데이터베이스 우측 상단 `...` (점 3개) 클릭
   - `Connections` 또는 `연결` 메뉴 선택
   - `+ Add connections` 클릭
   - 방금 만든 `광고 대시보드` 통합 선택

3. **데이터베이스 ID 복사**
   - 데이터베이스 URL 복사 (브라우저 주소창)
   - URL 형식: `https://www.notion.so/xxxxxxxxxxxxxxxxxxxx?v=yyyyyyyy`
   - `?` 앞의 긴 영숫자 문자열이 **데이터베이스 ID**입니다
   - 예: `https://www.notion.so/1a2b3c4d5e6f7g8h9i0j` → ID는 `1a2b3c4d5e6f7g8h9i0j`

### 2.3 노션 데이터베이스 구조 확인

대시보드가 제대로 작동하려면 노션 데이터베이스에 다음 컬럼이 있어야 합니다:

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| 광고주 | Title | 광고주 이름 |
| 구독료 | Number | 구독료 금액 |
| 준비중 | Number | 준비중 금액 |
| 날짜 | Date | 날짜 |

**컬럼이 없다면:**
- 데이터베이스 상단에서 `+ Add a property` 클릭하여 추가
- 컬럼 이름과 타입을 정확히 맞춰주세요

---

## 📊 3단계: 구글 시트 API 설정

### 3.1 Google Cloud Console 접속

1. **Google Cloud Console 열기**
   - 브라우저에서 https://console.cloud.google.com/ 접속
   - 구글 계정으로 로그인

### 3.2 새 프로젝트 만들기

1. **프로젝트 선택 드롭다운 클릭**
   - 화면 상단의 프로젝트 이름 클릭

2. **새 프로젝트 만들기**
   - `NEW PROJECT` 또는 `새 프로젝트` 버튼 클릭
   - 프로젝트 이름: `광고 대시보드` 입력
   - `Create` 또는 `만들기` 버튼 클릭
   - 프로젝트가 생성될 때까지 대기 (약 10초)

### 3.3 Google Sheets API 활성화

1. **API 라이브러리로 이동**
   - 왼쪽 메뉴에서 `APIs & Services` > `Library` 클릭
   - 또는 검색창에 "API Library" 검색

2. **Google Sheets API 검색**
   - 검색창에 `Google Sheets API` 입력
   - 검색 결과에서 `Google Sheets API` 클릭

3. **API 활성화**
   - `ENABLE` 또는 `사용` 버튼 클릭
   - 활성화 완료까지 대기

4. **Google Drive API도 활성화**
   - 다시 Library로 돌아가기
   - `Google Drive API` 검색
   - `ENABLE` 클릭

### 3.4 서비스 계정 만들기

1. **서비스 계정 페이지로 이동**
   - 왼쪽 메뉴에서 `APIs & Services` > `Credentials` 클릭

2. **서비스 계정 만들기**
   - 상단의 `+ CREATE CREDENTIALS` 클릭
   - `Service account` 선택

3. **서비스 계정 정보 입력**
   - Service account name: `ad-dashboard-service` 입력
   - Service account ID: 자동 생성됨
   - `CREATE AND CONTINUE` 클릭

4. **권한 설정 (선택사항)**
   - Role: `Basic` > `Editor` 선택 (또는 건너뛰기)
   - `CONTINUE` 클릭

5. **완료**
   - `DONE` 클릭

### 3.5 인증 키(JSON) 다운로드

1. **서비스 계정 목록에서 클릭**
   - 방금 만든 `ad-dashboard-service` 클릭

2. **키 탭으로 이동**
   - 상단 탭에서 `KEYS` 클릭

3. **키 생성**
   - `ADD KEY` 버튼 클릭
   - `Create new key` 선택
   - Key type: `JSON` 선택
   - `CREATE` 클릭

4. **JSON 파일 다운로드**
   - 자동으로 JSON 파일이 다운로드됩니다
   - 파일명 예: `ad-dashboard-428505-a1b2c3d4e5f6.json`

5. **JSON 파일을 프로젝트 폴더로 이동**
   - 다운로드된 JSON 파일을 복사
   - `C:\Users\samsung\Desktop\ad-dashboard` 폴더에 붙여넣기
   - 파일명을 `credentials.json`으로 변경

### 3.6 구글 시트에 서비스 계정 공유

1. **JSON 파일에서 이메일 찾기**
   - `credentials.json` 파일을 메모장으로 열기
   - `client_email` 항목 찾기
   - 예: `ad-dashboard-service@ad-dashboard-428505.iam.gserviceaccount.com`
   - 이메일 주소 전체를 복사

2. **각 구글 시트에 권한 부여**
   - GFA, 메타, 구글, 카카오모먼트, 틱톡 시트를 각각 열기
   - 우측 상단 `공유` 버튼 클릭
   - 복사한 서비스 계정 이메일 붙여넣기
   - 권한: `뷰어` 또는 `편집자` 선택
   - `완료` 클릭
   - **⚠️ 모든 시트에 대해 반복해야 합니다!**

### 3.7 구글 시트 ID 찾기

각 구글 시트의 URL에서 ID를 찾아야 합니다.

1. **시트 열기**
   - 구글 시트를 브라우저에서 열기

2. **URL에서 ID 복사**
   - URL 형식: `https://docs.google.com/spreadsheets/d/[시트ID]/edit#gid=0`
   - `/d/` 와 `/edit` 사이의 긴 문자열이 **시트 ID**입니다
   - 예: `1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p7q8r9s0`

3. **모든 시트의 ID 복사**
   - GFA 시트 ID
   - 메타 시트 ID
   - 구글 시트 ID
   - 카카오모먼트 시트 ID
   - 틱톡 시트 ID

### 3.8 구글 시트 데이터 구조 확인

각 구글 시트는 다음 컬럼이 있어야 합니다:

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| 날짜 | Date | 날짜 (예: 2025-01-15) |
| 취급고 | Number | 취급고 금액 |

**다른 컬럼명을 사용하는 경우:**
- `fetch_data.py` 파일에서 수정 가능
- 또는 시트의 컬럼명을 위와 같이 변경

---

## ⚙️ 4단계: 환경 변수 설정

### 4.1 .env 파일 만들기

1. **파일 탐색기 열기**
   - `C:\Users\samsung\Desktop\ad-dashboard` 폴더로 이동

2. **새 텍스트 파일 만들기**
   - 폴더 안에서 우클릭
   - `새로 만들기` > `텍스트 문서`
   - 파일명을 `.env`로 변경
   - **⚠️ 중요**: `.env`만 입력 (`.env.txt` 아님)

   **파일 확장자가 보이지 않는 경우:**
   - 파일 탐색기 상단 `보기` 탭 클릭
   - `파일 확장명` 체크박스 선택

3. **.env 파일 열기**
   - `.env` 파일을 메모장으로 열기 (우클릭 > 연결 프로그램 > 메모장)

### 4.2 .env 파일 내용 입력

아래 내용을 **복사해서** `.env` 파일에 **붙여넣기**하고, 대문자 부분만 수정:

```env
# ========================================
# 노션 API 설정
# ========================================
NOTION_TOKEN=여기에_노션_API_토큰을_붙여넣으세요
NOTION_DATABASE_ID=여기에_노션_데이터베이스_ID를_붙여넣으세요

# ========================================
# 구글 스프레드시트 API 설정
# ========================================
GOOGLE_SERVICE_ACCOUNT_FILE=credentials.json

GOOGLE_SHEET_GFA_ID=여기에_GFA_시트_ID를_붙여넣으세요
GOOGLE_SHEET_META_ID=여기에_메타_시트_ID를_붙여넣으세요
GOOGLE_SHEET_GOOGLE_ID=여기에_구글_시트_ID를_붙여넣으세요
GOOGLE_SHEET_KAKAO_ID=여기에_카카오_시트_ID를_붙여넣으세요
GOOGLE_SHEET_TIKTOK_ID=여기에_틱톡_시트_ID를_붙여넣으세요

# ========================================
# 대시보드 설정
# ========================================
MONTHLY_TARGET=100000000
REFRESH_INTERVAL=30
```

### 4.3 값 입력 예시

실제로 입력하면 이렇게 됩니다:

```env
NOTION_TOKEN=secret_AbCd123456789XyZ
NOTION_DATABASE_ID=1a2b3c4d5e6f7g8h9i0j

GOOGLE_SERVICE_ACCOUNT_FILE=credentials.json

GOOGLE_SHEET_GFA_ID=1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p7q8r9s0
GOOGLE_SHEET_META_ID=9s0r8q7p6o5n4m3l2k1j0i9h8g7f6e5d4c3b2a1
# ... 나머지도 동일하게

MONTHLY_TARGET=100000000
REFRESH_INTERVAL=30
```

### 4.4 파일 저장

- 메모장에서 `파일` > `저장` (또는 Ctrl+S)
- 메모장 닫기

---

## 🚀 5단계: 대시보드 실행

### 5.1 데이터 수집 테스트 (선택사항)

대시보드를 실행하기 전에 데이터가 제대로 수집되는지 테스트:

```bash
python fetch_data.py
```

**기대 결과:**
```
============================================================
🚀 데이터 수집 시작
============================================================

[1/2] 노션 데이터 수집
------------------------------------------------------------
✅ 노션 API 연결 성공!
📥 노션 데이터베이스에서 데이터를 가져오는 중...
✅ 노션에서 155개의 데이터를 가져왔습니다.

[2/2] 구글 시트 데이터 수집
------------------------------------------------------------
✅ 구글 시트 API 연결 성공!
📥 GFA 시트에서 데이터를 가져오는 중...
✅ GFA에서 31개의 데이터를 가져왔습니다.
...
```

**에러 발생 시:**
- 에러 메시지를 잘 읽고 [문제 해결](#문제-해결) 섹션 참고

### 5.2 대시보드 실행

명령 프롬프트에서 다음 명령어 실행:

```bash
streamlit run dashboard.py
```

**기대 결과:**

```
You can now view your Streamlit app in your browser.

Local URL: http://localhost:8501
Network URL: http://192.168.x.x:8501
```

### 5.3 브라우저에서 대시보드 열기

1. **자동으로 브라우저가 열림**
   - 보통 자동으로 `http://localhost:8501`이 열립니다

2. **수동으로 열기**
   - 브라우저 주소창에 `http://localhost:8501` 입력

### 5.4 대시보드 사용하기

**주요 기능:**

1. **상단 KPI 카드**
   - 전체 구독료, 준비중, 취급고, 목표 달성률 표시

2. **목표 달성률 게이지**
   - 현재 달성률을 게이지로 시각화

3. **주차별 그래프**
   - 왼쪽: 구독료 + 준비중 추이
   - 오른쪽: 매체별 취급고 추이

4. **월별 그래프**
   - 왼쪽: 월별 구독료 + 준비중
   - 오른쪽: 월별 매체별 취급고

5. **원본 데이터 테이블**
   - 노션 데이터와 구글 시트 데이터 확인
   - 필터링 및 정렬 가능
   - CSV 다운로드 가능

**사이드바 기능:**

- **월간 목표 금액 설정**: 목표 달성률 계산에 사용
- **데이터 새로고침**: 최신 데이터로 업데이트

### 5.5 대시보드 종료

명령 프롬프트에서:
- `Ctrl + C` 누르기
- `Y` 입력하고 Enter (종료 확인)

---

## 🔧 문제 해결

### 일반적인 에러

#### 1. `ModuleNotFoundError: No module named 'streamlit'`

**원인**: 라이브러리가 설치되지 않음

**해결 방법**:
```bash
pip install -r requirements.txt
```

#### 2. `FileNotFoundError: [Errno 2] No such file or directory: '.env'`

**원인**: `.env` 파일이 없거나 잘못된 위치에 있음

**해결 방법**:
1. 프로젝트 폴더에 `.env` 파일이 있는지 확인
2. [4단계](#4단계-환경-변수-설정) 다시 수행

#### 3. `notion_client.errors.APIResponseError: Could not find database`

**원인**:
- 노션 데이터베이스 ID가 잘못됨
- 통합(Integration)이 데이터베이스에 연결되지 않음

**해결 방법**:
1. 노션 데이터베이스 ID가 정확한지 확인
2. 데이터베이스에 통합을 연결했는지 확인 ([2.2 참고](#22-노션-데이터베이스에-통합-연결))

#### 4. `gspread.exceptions.APIError: PERMISSION_DENIED`

**원인**: 구글 시트에 서비스 계정 권한이 없음

**해결 방법**:
1. `credentials.json`에서 `client_email` 확인
2. 구글 시트에 해당 이메일을 공유 ([3.6 참고](#36-구글-시트에-서비스-계정-공유))

#### 5. `FileNotFoundError: credentials.json`

**원인**: 구글 서비스 계정 JSON 파일이 없음

**해결 방법**:
1. JSON 파일을 다운로드했는지 확인
2. 파일명을 `credentials.json`으로 변경
3. 프로젝트 폴더에 위치시키기

#### 6. 포트 8501이 이미 사용 중

**원인**: Streamlit이 이미 실행 중이거나 다른 프로그램이 포트를 사용

**해결 방법**:
```bash
# 다른 포트로 실행
streamlit run dashboard.py --server.port 8502
```

#### 7. 데이터가 표시되지 않음

**원인**:
- API 키가 잘못됨
- 데이터베이스/시트가 비어있음
- 컬럼명이 맞지 않음

**해결 방법**:
1. `.env` 파일의 모든 값이 정확한지 확인
2. 노션/구글 시트에 데이터가 있는지 확인
3. 컬럼명이 정확한지 확인 ([2.3](#23-노션-데이터베이스-구조-확인), [3.8](#38-구글-시트-데이터-구조-확인) 참고)

### Windows 관련 문제

#### 파일 확장자가 보이지 않음

1. 파일 탐색기 열기
2. 상단 `보기` 탭 클릭
3. `파일 확장명` 체크박스 선택

#### Python 명령어가 작동하지 않음

1. Python이 설치되었는지 확인
2. 환경 변수 PATH에 Python이 추가되었는지 확인
   - `제어판` > `시스템` > `고급 시스템 설정`
   - `환경 변수` 버튼 클릭
   - `Path` 편집

---

## 📚 추가 정보

### 프로젝트 파일 설명

| 파일명 | 설명 |
|--------|------|
| `dashboard.py` | Streamlit 대시보드 메인 코드 |
| `fetch_data.py` | 노션/구글 시트 데이터 수집 |
| `utils.py` | 데이터 처리 유틸리티 함수 |
| `requirements.txt` | 필요한 Python 라이브러리 목록 |
| `.env` | API 키 및 환경 변수 (직접 생성) |
| `.env.example` | 환경 변수 예시 템플릿 |
| `credentials.json` | 구글 API 인증 파일 (직접 생성) |
| `.gitignore` | Git에서 제외할 파일 목록 |

### 자동 실행 설정 (고급)

매번 명령어를 입력하기 귀찮다면 배치 파일을 만들 수 있습니다.

1. **배치 파일 만들기**
   - 프로젝트 폴더에서 우클릭 > 새로 만들기 > 텍스트 문서
   - 파일명: `실행.bat`

2. **내용 입력**
   ```batch
   @echo off
   cd /d C:\Users\samsung\Desktop\ad-dashboard
   streamlit run dashboard.py
   pause
   ```

3. **실행**
   - `실행.bat` 파일 더블클릭

### 데이터 캐시 지우기

데이터가 업데이트되지 않는다면:

1. 대시보드 사이드바에서 "🔄 데이터 새로고침" 클릭
2. 또는 명령 프롬프트에서 Streamlit 재실행

### 사용자 정의

#### 월간 목표 금액 변경

`.env` 파일에서:
```env
MONTHLY_TARGET=150000000  # 1억 5천만원으로 변경
```

#### 데이터 갱신 간격 변경

`dashboard.py` 파일에서 `@st.cache_data(ttl=1800)` 수정:
```python
@st.cache_data(ttl=3600)  # 1시간 (3600초)
```

---

## 🆘 도움이 필요하신가요?

에러 메시지를 복사해서 다음 정보와 함께 문의하세요:

1. 에러 메시지 전체
2. 어떤 단계에서 발생했는지
3. `.env` 파일 내용 (단, API 키는 제외)

---

## 📝 라이선스

이 프로젝트는 교육 및 개인 사용 목적으로 제공됩니다.

---

**축하합니다! 🎉**

이제 광고 대시보드를 성공적으로 설정하고 실행했습니다.
데이터를 실시간으로 확인하고 인사이트를 얻으세요!
