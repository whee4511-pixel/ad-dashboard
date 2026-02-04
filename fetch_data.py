"""
데이터 수집 모듈
노션 데이터베이스와 구글 스프레드시트에서 데이터를 가져옵니다.
"""

import os
from datetime import datetime
from typing import Dict, List, Optional
import pandas as pd
from dotenv import load_dotenv

# 환경 변수 로드
load_dotenv()


class NotionDataFetcher:
    """노션 데이터베이스에서 데이터를 가져오는 클래스"""

    def __init__(self):
        """노션 API 클라이언트 초기화"""
        try:
            from notion_client import Client
            self.token = os.getenv('NOTION_TOKEN')
            if not self.token:
                raise ValueError("NOTION_TOKEN이 .env 파일에 설정되지 않았습니다.")

            self.client = Client(auth=self.token)
            self.database_id = os.getenv('NOTION_DATABASE_ID')
            print("✅ 노션 API 연결 성공!")

        except ImportError:
            raise ImportError("notion-client 라이브러리가 설치되지 않았습니다. 'pip install notion-client'를 실행하세요.")
        except Exception as e:
            raise Exception(f"노션 API 초기화 실패: {str(e)}")

    def fetch_subscription_data(self) -> pd.DataFrame:
        """
        노션 데이터베이스에서 구독료 및 준비중 금액 데이터 가져오기

        Returns:
            pd.DataFrame: 날짜별 구독료 및 준비중 금액 데이터
        """
        try:
            if not self.database_id:
                print("⚠️ NOTION_DATABASE_ID가 설정되지 않았습니다. 샘플 데이터를 사용합니다.")
                return self._get_sample_notion_data()

            # 노션 데이터베이스 쿼리
            print("📥 노션 데이터베이스에서 데이터를 가져오는 중...")
            results = self.client.databases.query(
                database_id=self.database_id,
                sorts=[{"property": "날짜", "direction": "descending"}]
            )

            # 데이터 파싱
            data = []
            for page in results.get('results', []):
                properties = page.get('properties', {})

                # 날짜 추출
                date_prop = properties.get('날짜', {})
                date_value = None
                if date_prop.get('type') == 'date' and date_prop.get('date'):
                    date_value = date_prop['date'].get('start')

                # 광고주 추출
                advertiser_prop = properties.get('광고주', {})
                advertiser = None
                if advertiser_prop.get('type') == 'title':
                    title_list = advertiser_prop.get('title', [])
                    if title_list:
                        advertiser = title_list[0].get('plain_text', '')

                # 구독료 추출
                subscription_prop = properties.get('구독료', {})
                subscription = subscription_prop.get('number', 0) if subscription_prop.get('type') == 'number' else 0

                # 준비중 추출
                preparing_prop = properties.get('준비중', {})
                preparing = preparing_prop.get('number', 0) if preparing_prop.get('type') == 'number' else 0

                # 합계 계산
                total = subscription + preparing

                if date_value and advertiser:
                    data.append({
                        '날짜': date_value,
                        '광고주': advertiser,
                        '구독료': subscription,
                        '준비중': preparing,
                        '합계': total
                    })

            df = pd.DataFrame(data)
            if not df.empty:
                df['날짜'] = pd.to_datetime(df['날짜'])
                df = df.sort_values('날짜')
                print(f"✅ 노션에서 {len(df)}개의 데이터를 가져왔습니다.")
            else:
                print("⚠️ 노션 데이터베이스가 비어있습니다. 샘플 데이터를 사용합니다.")
                df = self._get_sample_notion_data()

            return df

        except Exception as e:
            print(f"❌ 노션 데이터 가져오기 실패: {str(e)}")
            print("⚠️ 샘플 데이터를 사용합니다.")
            return self._get_sample_notion_data()

    def _get_sample_notion_data(self) -> pd.DataFrame:
        """샘플 노션 데이터 생성 (테스트용)"""
        dates = pd.date_range(start='2025-01-01', end='2025-01-31', freq='D')
        data = []

        advertisers = ['광고주A', '광고주B', '광고주C', '광고주D', '광고주E']

        for date in dates:
            for advertiser in advertisers:
                subscription = 1000000 + (hash(str(date) + advertiser) % 500000)
                preparing = 500000 + (hash(str(date) + advertiser + 'prep') % 300000)
                data.append({
                    '날짜': date,
                    '광고주': advertiser,
                    '구독료': subscription,
                    '준비중': preparing,
                    '합계': subscription + preparing
                })

        return pd.DataFrame(data)


class GoogleSheetsFetcher:
    """구글 스프레드시트에서 데이터를 가져오는 클래스"""

    def __init__(self):
        """구글 시트 API 클라이언트 초기화"""
        try:
            import gspread
            from google.oauth2.service_account import Credentials

            self.credentials_file = os.getenv('GOOGLE_SERVICE_ACCOUNT_FILE', 'credentials.json')

            if not os.path.exists(self.credentials_file):
                print(f"⚠️ {self.credentials_file} 파일이 없습니다. 샘플 데이터를 사용합니다.")
                self.client = None
                return

            # 구글 시트 API 스코프 설정
            scopes = [
                'https://www.googleapis.com/auth/spreadsheets.readonly',
                'https://www.googleapis.com/auth/drive.readonly'
            ]

            creds = Credentials.from_service_account_file(
                self.credentials_file,
                scopes=scopes
            )
            self.client = gspread.authorize(creds)

            # 시트 ID 로드
            self.sheet_ids = {
                'GFA': os.getenv('GOOGLE_SHEET_GFA_ID'),
                '메타': os.getenv('GOOGLE_SHEET_META_ID'),
                '구글': os.getenv('GOOGLE_SHEET_GOOGLE_ID'),
                '카카오모먼트': os.getenv('GOOGLE_SHEET_KAKAO_ID'),
                '틱톡': os.getenv('GOOGLE_SHEET_TIKTOK_ID')
            }

            print("✅ 구글 시트 API 연결 성공!")

        except ImportError:
            raise ImportError("gspread 라이브러리가 설치되지 않았습니다. 'pip install gspread google-auth'를 실행하세요.")
        except Exception as e:
            print(f"⚠️ 구글 시트 API 초기화 경고: {str(e)}")
            self.client = None

    def fetch_media_spending(self) -> pd.DataFrame:
        """
        구글 시트에서 매체별 취급고 데이터 가져오기

        Returns:
            pd.DataFrame: 날짜별 매체별 취급고 데이터
        """
        if not self.client:
            print("⚠️ 구글 시트 API가 연결되지 않았습니다. 샘플 데이터를 사용합니다.")
            return self._get_sample_google_sheets_data()

        all_data = []

        for media_name, sheet_id in self.sheet_ids.items():
            if not sheet_id:
                print(f"⚠️ {media_name} 시트 ID가 설정되지 않았습니다.")
                continue

            try:
                print(f"📥 {media_name} 시트에서 데이터를 가져오는 중...")

                # 시트 열기
                sheet = self.client.open_by_key(sheet_id).sheet1

                # 모든 데이터 가져오기
                records = sheet.get_all_records()

                # 데이터프레임 변환
                df = pd.DataFrame(records)

                # 날짜 컬럼 찾기 (다양한 이름 처리)
                date_columns = ['날짜', 'date', 'Date', '일자']
                date_col = None
                for col in date_columns:
                    if col in df.columns:
                        date_col = col
                        break

                # 취급고 컬럼 찾기
                spending_columns = ['취급고', '금액', 'spending', 'amount']
                spending_col = None
                for col in spending_columns:
                    if col in df.columns:
                        spending_col = col
                        break

                if date_col and spending_col:
                    df['날짜'] = pd.to_datetime(df[date_col], errors='coerce')
                    df['매체'] = media_name
                    df['취급고'] = pd.to_numeric(df[spending_col], errors='coerce')

                    # 유효한 데이터만 선택
                    df = df[['날짜', '매체', '취급고']].dropna()
                    all_data.append(df)

                    print(f"✅ {media_name}에서 {len(df)}개의 데이터를 가져왔습니다.")
                else:
                    print(f"⚠️ {media_name} 시트에서 필요한 컬럼을 찾을 수 없습니다.")

            except Exception as e:
                print(f"❌ {media_name} 시트 데이터 가져오기 실패: {str(e)}")

        if all_data:
            result_df = pd.concat(all_data, ignore_index=True)
            result_df = result_df.sort_values('날짜')
            print(f"✅ 총 {len(result_df)}개의 매체 데이터를 가져왔습니다.")
            return result_df
        else:
            print("⚠️ 구글 시트에서 데이터를 가져오지 못했습니다. 샘플 데이터를 사용합니다.")
            return self._get_sample_google_sheets_data()

    def _get_sample_google_sheets_data(self) -> pd.DataFrame:
        """샘플 구글 시트 데이터 생성 (테스트용)"""
        dates = pd.date_range(start='2025-01-01', end='2025-01-31', freq='D')
        media_list = ['GFA', '메타', '구글', '카카오모먼트', '틱톡']

        data = []
        for date in dates:
            for media in media_list:
                spending = 5000000 + (hash(str(date) + media) % 3000000)
                data.append({
                    '날짜': date,
                    '매체': media,
                    '취급고': spending
                })

        return pd.DataFrame(data)


def fetch_all_data() -> Dict[str, pd.DataFrame]:
    """
    모든 데이터 소스에서 데이터를 가져오는 메인 함수

    Returns:
        Dict[str, pd.DataFrame]: 노션 데이터와 구글 시트 데이터를 포함하는 딕셔너리
    """
    print("\n" + "="*60)
    print("🚀 데이터 수집 시작")
    print("="*60 + "\n")

    # 노션 데이터 가져오기
    print("[1/2] 노션 데이터 수집")
    print("-" * 60)
    try:
        notion_fetcher = NotionDataFetcher()
        notion_data = notion_fetcher.fetch_subscription_data()
    except Exception as e:
        print(f"❌ 노션 데이터 수집 실패: {str(e)}")
        notion_data = pd.DataFrame()

    print()

    # 구글 시트 데이터 가져오기
    print("[2/2] 구글 시트 데이터 수집")
    print("-" * 60)
    try:
        google_fetcher = GoogleSheetsFetcher()
        google_data = google_fetcher.fetch_media_spending()
    except Exception as e:
        print(f"❌ 구글 시트 데이터 수집 실패: {str(e)}")
        google_data = pd.DataFrame()

    print()
    print("="*60)
    print("✅ 데이터 수집 완료!")
    print("="*60 + "\n")

    return {
        'notion': notion_data,
        'google_sheets': google_data
    }


if __name__ == "__main__":
    # 테스트 실행
    data = fetch_all_data()

    print("\n📊 수집된 데이터 미리보기:")
    print("\n[노션 데이터]")
    print(data['notion'].head())
    print(f"\n총 {len(data['notion'])}개 행")

    print("\n[구글 시트 데이터]")
    print(data['google_sheets'].head())
    print(f"\n총 {len(data['google_sheets'])}개 행")
