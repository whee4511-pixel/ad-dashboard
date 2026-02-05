# 📊 광고 통합 대시보드

노션(Notion)과 구글 스프레드시트 데이터를 통합하여 시각화하는 웹 대시보드입니다.

## 🎯 주요 기능

### 1. KPI 카드
- **구독료 합계**: 노션에서 가져온 광고주별 구독료 총합
- **준비중 합계**: 노션에서 가져온 준비중 금액 총합
- **취급고 합계**: 구글 스프레드시트에서 가져온 모든 매체의 취급고 총합
- **목표 달성률**: 설정한 월간 목표 대비 현재 달성률

### 2. 시각화 차트
- **주차별 그래프**:
  - 구독료 + 준비중 금액의 주차별 추이 (막대 그래프)
  - 매체별 취급고 주차별 추이 (선 그래프)
- **월별 그래프**:
  - 구독료 + 준비중 금액의 월별 추이 (막대 그래프)
  - 매체별 취급고 월별 비교 (그룹 막대 그래프)
- **게이지 차트**: 목표 달성률을 직관적으로 표시

### 3. 데이터 테이블
- 구독료, 준비중, 매체별 데이터를 탭으로 구분하여 표시
- 필터링 및 정렬 기능
- CSV 파일로 다운로드 가능

## 📁 프로젝트 구조

```
ad-dashboard/
├── fetch_data.py        # 노션/구글시트에서 데이터 가져오기
├── dashboard.py         # Streamlit 대시보드 메인 파일
├── requirements.txt     # 필요한 Python 라이브러리 목록
├── .env.example         # 환경변수 템플릿
├── .env                 # 실제 환경변수 (직접 생성 필요)
├── credentials.json     # 구글 API 인증 파일 (직접 생성 필요)
└── README.md            # 이 파일
```

## 🚀 설치 및 실행 가이드

### 1. 사전 준비사항

- **Python 3.8 이상** 설치
- **노션(Notion) 계정** 및 API 토큰
- **구글 클라우드(Google Cloud)** 프로젝트 및 서비스 계정

### 2. Python 가상환경 생성 (권장)

```bash
# 가상환경 생성
python -m venv venv

# 가상환경 활성화
# Windows:
venv\Scripts\activate

# macOS/Linux:
source venv/bin/activate
```

### 3. 필요한 라이브러리 설치

```bash
pip install -r requirements.txt
```

### 4. 노션(Notion) API 설정

#### 4-1. 노션 통합(Integration) 생성

1. [https://www.notion.so/my-integrations](https://www.notion.so/my-integrations) 접속
2. **"+ New integration"** 클릭
3. 이름 입력 (예: "광고 대시보드")
4. **"Submit"** 클릭
5. **"Internal Integration Token"** 복사 (나중에 사용)

#### 4-2. 노션 데이터베이스 공유

1. 노션에서 사용할 데이터베이스 페이지 열기
2. 우측 상단 **"Share"** 클릭
3. 생성한 통합(Integration) 이름 검색 후 **"Invite"**
4. 데이터베이스 ID 복사:
   - 데이터베이스 URL: `https://www.notion.so/{workspace}/{database_id}?v=...`
   - `database_id` 부분을 복사

#### 4-3. 데이터베이스 구조

**구독료 데이터베이스 예시:**
- 광고주명 (제목)
- 금액 (숫자)
- 시작일 (날짜)
- 종료일 (날짜)

**준비중 데이터베이스 예시:**
- 광고주명 (제목)
- 금액 (숫자)
- 시작일 (날짜)

> ⚠️ 실제 데이터베이스의 컬럼명에 맞게 `fetch_data.py`와 `dashboard.py` 파일을 수정해야 합니다.

### 5. 구글 스프레드시트 API 설정

#### 5-1. 구글 클라우드 프로젝트 생성

1. [Google Cloud Console](https://console.cloud.google.com/) 접속
2. 새 프로젝트 생성 또는 기존 프로젝트 선택
3. "API 및 서비스" > "라이브러리" 메뉴 이동
4. 다음 API를 검색하여 **"사용 설정"**:
   - Google Sheets API
   - Google Drive API

#### 5-2. 서비스 계정 생성

1. "API 및 서비스" > "사용자 인증 정보" 메뉴 이동
2. **"사용자 인증 정보 만들기"** > **"서비스 계정"** 선택
3. 서비스 계정 이름 입력 후 **"만들기"**
4. 역할 선택 (편집자 권한 추천)
5. **"완료"** 클릭

#### 5-3. JSON 키 다운로드

1. 생성된 서비스 계정 클릭
2. **"키"** 탭으로 이동
3. **"키 추가"** > **"새 키 만들기"**
4. **JSON** 형식 선택 후 **"만들기"**
5. 다운로드된 JSON 파일을 프로젝트 폴더에 `credentials.json`으로 저장

#### 5-4. 스프레드시트 공유

1. 구글 스프레드시트 열기
2. **"공유"** 버튼 클릭
3. `credentials.json` 파일에서 `client_email` 값 복사
4. 해당 이메일 주소에 **"편집자"** 권한으로 공유

#### 5-5. 스프레드시트 구조

**각 매체별 시트 예시:**
- 날짜 (예: 2024-01-15)
- 광고주명
- 취급고 (숫자)
- 기타 정보...

**시트 이름:**
- GFA
- 메타
- 구글
- 카카오
- 틱톡

> ⚠️ 실제 시트의 컬럼명과 시트 이름에 맞게 `.env` 파일과 코드를 수정해야 합니다.

### 6. 환경변수 설정

#### 6-1. .env 파일 생성

```bash
# .env.example을 복사하여 .env 파일 생성
cp .env.example .env
```

#### 6-2. .env 파일 수정

`.env` 파일을 열어 아래 값들을 실제 값으로 수정:

```env
# 노션 API 설정
NOTION_TOKEN=secret_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
NOTION_SUBSCRIPTION_DB_ID=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
NOTION_PREPARING_DB_ID=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# 구글 스프레드시트 API 설정
GOOGLE_CREDENTIALS_FILE=credentials.json
GOOGLE_SHEET_ID=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# 시트 이름 (실제 시트 이름과 일치해야 함)
SHEET_NAME_GFA=GFA
SHEET_NAME_META=메타
SHEET_NAME_GOOGLE=구글
SHEET_NAME_KAKAO=카카오
SHEET_NAME_TIKTOK=틱톡

# 대시보드 설정
MONTHLY_TARGET=100000000
DASHBOARD_TITLE=광고 통합 대시보드
```

### 7. 데이터 가져오기 테스트

```bash
# fetch_data.py 파일을 직접 실행하여 데이터 연결 테스트
python fetch_data.py
```

정상적으로 작동하면 각 데이터소스에서 가져온 데이터가 출력됩니다.

### 8. 대시보드 실행

```bash
streamlit run dashboard.py
```

브라우저가 자동으로 열리며 `http://localhost:8501`에서 대시보드를 확인할 수 있습니다.

## 🔧 커스터마이징

### 데이터베이스 컬럼명 수정

프로젝트의 데이터베이스와 스프레드시트 구조에 맞게 다음 파일들을 수정해야 합니다:

#### fetch_data.py
- `NotionDataFetcher.get_subscription_data()`: 구독료 DB 컬럼명
- `NotionDataFetcher.get_preparing_data()`: 준비중 DB 컬럼명
- `GoogleSheetsDataFetcher.fetch_sheet_data()`: 스프레드시트 컬럼명

#### dashboard.py
- `plot_weekly_revenue_trend()`: 주차별 집계에 사용되는 컬럼명
- `plot_weekly_media_trend()`: 매체별 집계에 사용되는 컬럼명
- `plot_monthly_revenue_trend()`: 월별 집계에 사용되는 컬럼명
- `plot_monthly_media_trend()`: 월별 집계에 사용되는 컬럼명
- `main()`: 합계 계산에 사용되는 컬럼명

### 차트 색상 변경

`dashboard.py`의 각 차트 생성 함수에서 `marker_color` 파라미터를 수정하여 색상을 변경할 수 있습니다.

```python
# 예시
marker_color='#1f77b4'  # 파란색
marker_color='#ff7f0e'  # 주황색
marker_color='#2ca02c'  # 초록색
```

### 목표 금액 변경

`.env` 파일의 `MONTHLY_TARGET` 값을 수정하거나, 대시보드 사이드바에서 직접 변경할 수 있습니다.

## 📝 주요 파일 설명

### fetch_data.py

**역할**: 노션과 구글 스프레드시트에서 데이터를 가져오는 모듈

**주요 클래스:**
- `NotionDataFetcher`: 노션 API를 사용하여 데이터베이스 조회
- `GoogleSheetsDataFetcher`: 구글 스프레드시트 API를 사용하여 시트 조회

**주요 함수:**
- `fetch_all_data()`: 모든 데이터를 한 번에 가져오는 메인 함수

### dashboard.py

**역할**: Streamlit을 사용한 웹 대시보드 메인 파일

**주요 함수:**
- `display_kpi_cards()`: KPI 카드 표시
- `create_gauge_chart()`: 게이지 차트 생성
- `plot_weekly_revenue_trend()`: 주차별 수익 추이 그래프
- `plot_weekly_media_trend()`: 주차별 매체 취급고 그래프
- `plot_monthly_revenue_trend()`: 월별 수익 추이 그래프
- `plot_monthly_media_trend()`: 월별 매체 취급고 그래프
- `display_data_table()`: 데이터 테이블 표시 및 CSV 다운로드
- `main()`: 대시보드 메인 함수

## 🐛 문제 해결

### 노션 API 오류

**증상**: `NOTION_TOKEN이 .env 파일에 설정되지 않았습니다.`

**해결**:
1. `.env` 파일이 프로젝트 루트에 있는지 확인
2. `NOTION_TOKEN` 값이 올바르게 입력되었는지 확인
3. 토큰 앞뒤에 따옴표나 공백이 없는지 확인

### 구글 API 인증 오류

**증상**: `구글 스프레드시트 인증 중 오류 발생`

**해결**:
1. `credentials.json` 파일이 프로젝트 루트에 있는지 확인
2. Google Sheets API와 Google Drive API가 활성화되어 있는지 확인
3. 서비스 계정 이메일이 스프레드시트에 공유되어 있는지 확인

### 데이터가 표시되지 않음

**증상**: 대시보드는 실행되지만 데이터가 표시되지 않음

**해결**:
1. `python fetch_data.py`를 실행하여 데이터 연결 테스트
2. 노션 데이터베이스와 구글 스프레드시트의 컬럼명이 코드와 일치하는지 확인
3. 데이터베이스/스프레드시트에 실제 데이터가 있는지 확인

### 포트 충돌

**증상**: `Port 8501 is already in use`

**해결**:
```bash
# 다른 포트로 실행
streamlit run dashboard.py --server.port 8502
```

## 📚 사용된 기술 스택

- **Python 3.8+**: 프로그래밍 언어
- **Streamlit**: 웹 대시보드 프레임워크
- **Plotly**: 인터랙티브 차트 라이브러리
- **Pandas**: 데이터 처리 및 분석
- **Notion API**: 노션 데이터베이스 연동
- **Google Sheets API**: 구글 스프레드시트 연동

## 📄 라이선스

이 프로젝트는 MIT 라이선스를 따릅니다.

## 🤝 기여

버그 리포트, 기능 제안, 풀 리퀘스트를 환영합니다!

## 📞 문의

프로젝트 관련 문의사항이 있으시면 이슈를 등록해주세요.

---

**제작일**: 2024
**버전**: 1.0.0
