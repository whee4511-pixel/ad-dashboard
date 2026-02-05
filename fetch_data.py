"""
fetch_data.py
노션(Notion)과 구글 스프레드시트에서 데이터를 가져오는 모듈

이 파일은 다음 기능을 제공합니다:
1. 노션 데이터베이스에서 광고주별 구독료 및 준비중 금액 가져오기
2. 구글 스프레드시트에서 매체별 취급고 데이터 가져오기
3. 데이터를 판다스 DataFrame 형태로 변환하여 반환
"""

import os
from datetime import datetime
from dotenv import load_dotenv
import pandas as pd
from notion_client import Client
import gspread
from google.oauth2.service_account import Credentials

# .env 파일에서 환경변수 불러오기
load_dotenv()


class NotionDataFetcher:
    """
    노션 데이터베이스에서 데이터를 가져오는 클래스

    노션 API를 사용하여 여러 데이터베이스에서 광고주 정보, 구독료, 준비중 금액 등을
    가져와서 판다스 DataFrame으로 변환합니다.
    """

    def __init__(self):
        """
        노션 클라이언트 초기화
        환경변수에서 NOTION_TOKEN을 읽어와 인증합니다.
        """
        # 환경변수에서 노션 토큰 가져오기
        self.notion_token = os.getenv("NOTION_TOKEN")

        if not self.notion_token:
            raise ValueError("NOTION_TOKEN이 .env 파일에 설정되지 않았습니다.")

        # 노션 클라이언트 생성
        self.client = Client(auth=self.notion_token)

    def fetch_database(self, database_id):
        """
        특정 노션 데이터베이스의 모든 데이터를 가져오는 함수

        Args:
            database_id (str): 노션 데이터베이스 ID

        Returns:
            list: 데이터베이스의 모든 페이지(행) 정보를 담은 리스트
        """
        try:
            # 데이터베이스 쿼리 (모든 데이터 가져오기)
            response = self.client.databases.query(database_id=database_id)
            return response.get("results", [])
        except Exception as e:
            print(f"노션 데이터베이스 조회 중 오류 발생: {e}")
            return []

    def parse_notion_property(self, prop):
        """
        노션 속성(property) 값을 파이썬 기본 타입으로 변환

        노션 API는 복잡한 JSON 구조로 데이터를 반환하므로,
        이를 사람이 읽기 쉬운 형태로 변환합니다.

        Args:
            prop (dict): 노션 속성 객체

        Returns:
            파싱된 값 (str, int, float, datetime 등)
        """
        prop_type = prop.get("type")

        # 제목(title) 타입
        if prop_type == "title":
            titles = prop.get("title", [])
            return titles[0].get("plain_text", "") if titles else ""

        # 리치텍스트(rich_text) 타입
        elif prop_type == "rich_text":
            texts = prop.get("rich_text", [])
            return texts[0].get("plain_text", "") if texts else ""

        # 숫자(number) 타입
        elif prop_type == "number":
            return prop.get("number", 0)

        # 날짜(date) 타입
        elif prop_type == "date":
            date_obj = prop.get("date")
            if date_obj:
                return date_obj.get("start", "")
            return ""

        # 선택(select) 타입
        elif prop_type == "select":
            select_obj = prop.get("select")
            return select_obj.get("name", "") if select_obj else ""

        # 다중선택(multi_select) 타입
        elif prop_type == "multi_select":
            options = prop.get("multi_select", [])
            return ", ".join([opt.get("name", "") for opt in options])

        # 체크박스(checkbox) 타입
        elif prop_type == "checkbox":
            return prop.get("checkbox", False)

        # 기타 타입은 빈 문자열 반환
        return ""

    def get_subscription_data(self):
        """
        구독료 데이터베이스에서 데이터를 가져와 DataFrame으로 변환

        Returns:
            pd.DataFrame: 광고주별 구독료 정보를 담은 데이터프레임
                         컬럼: 광고주명, 구독료, 시작일, 종료일 등
        """
        db_id = os.getenv("NOTION_SUBSCRIPTION_DB_ID")

        if not db_id:
            print("경고: NOTION_SUBSCRIPTION_DB_ID가 설정되지 않았습니다.")
            return pd.DataFrame()

        # 데이터베이스에서 모든 페이지 가져오기
        pages = self.fetch_database(db_id)

        # 데이터를 저장할 리스트
        data_list = []

        # 각 페이지(행)를 순회하며 데이터 추출
        for page in pages:
            properties = page.get("properties", {})

            # 각 속성을 파싱하여 딕셔너리 생성
            # 실제 노션 데이터베이스의 컬럼명에 맞게 수정 필요
            row_data = {}
            for prop_name, prop_value in properties.items():
                row_data[prop_name] = self.parse_notion_property(prop_value)

            data_list.append(row_data)

        # DataFrame으로 변환
        df = pd.DataFrame(data_list)
        return df

    def get_preparing_data(self):
        """
        준비중 금액 데이터베이스에서 데이터를 가져와 DataFrame으로 변환

        Returns:
            pd.DataFrame: 광고주별 준비중 금액 정보를 담은 데이터프레임
        """
        db_id = os.getenv("NOTION_PREPARING_DB_ID")

        if not db_id:
            print("경고: NOTION_PREPARING_DB_ID가 설정되지 않았습니다.")
            return pd.DataFrame()

        # 데이터베이스에서 모든 페이지 가져오기
        pages = self.fetch_database(db_id)

        # 데이터를 저장할 리스트
        data_list = []

        # 각 페이지(행)를 순회하며 데이터 추출
        for page in pages:
            properties = page.get("properties", {})

            # 각 속성을 파싱하여 딕셔너리 생성
            row_data = {}
            for prop_name, prop_value in properties.items():
                row_data[prop_name] = self.parse_notion_property(prop_value)

            data_list.append(row_data)

        # DataFrame으로 변환
        df = pd.DataFrame(data_list)
        return df


class GoogleSheetsDataFetcher:
    """
    구글 스프레드시트에서 데이터를 가져오는 클래스

    구글 스프레드시트 API를 사용하여 여러 시트에서 매체별 취급고 데이터를
    가져와서 판다스 DataFrame으로 변환합니다.
    """

    def __init__(self):
        """
        구글 스프레드시트 클라이언트 초기화
        서비스 계정 인증 방식을 사용합니다.
        """
        # 인증에 필요한 스코프(권한) 정의
        scopes = [
            'https://www.googleapis.com/auth/spreadsheets.readonly',
            'https://www.googleapis.com/auth/drive.readonly'
        ]

        # 서비스 계정 인증 파일 경로
        creds_file = os.getenv("GOOGLE_CREDENTIALS_FILE", "credentials.json")

        try:
            # 인증 정보 생성
            credentials = Credentials.from_service_account_file(
                creds_file,
                scopes=scopes
            )

            # gspread 클라이언트 생성
            self.client = gspread.authorize(credentials)

            # 스프레드시트 ID 가져오기
            self.spreadsheet_id = os.getenv("GOOGLE_SHEET_ID")

            if not self.spreadsheet_id:
                raise ValueError("GOOGLE_SHEET_ID가 .env 파일에 설정되지 않았습니다.")

            # 스프레드시트 열기
            self.spreadsheet = self.client.open_by_key(self.spreadsheet_id)

        except Exception as e:
            print(f"구글 스프레드시트 인증 중 오류 발생: {e}")
            self.client = None
            self.spreadsheet = None

    def fetch_sheet_data(self, sheet_name):
        """
        특정 시트의 데이터를 DataFrame으로 가져오기

        Args:
            sheet_name (str): 시트 이름

        Returns:
            pd.DataFrame: 시트의 데이터를 담은 데이터프레임
        """
        if not self.spreadsheet:
            print("스프레드시트가 초기화되지 않았습니다.")
            return pd.DataFrame()

        try:
            # 시트 선택
            worksheet = self.spreadsheet.worksheet(sheet_name)

            # 모든 데이터 가져오기 (첫 행을 헤더로 사용)
            data = worksheet.get_all_records()

            # DataFrame으로 변환
            df = pd.DataFrame(data)

            # '매체' 컬럼 추가 (어느 매체의 데이터인지 표시)
            df['매체'] = sheet_name

            return df

        except Exception as e:
            print(f"시트 '{sheet_name}' 조회 중 오류 발생: {e}")
            return pd.DataFrame()

    def get_all_media_data(self):
        """
        모든 매체의 취급고 데이터를 가져와 하나의 DataFrame으로 통합

        Returns:
            pd.DataFrame: 모든 매체의 취급고 데이터를 통합한 데이터프레임
        """
        # 각 매체별 시트 이름 가져오기
        sheet_names = {
            'GFA': os.getenv("SHEET_NAME_GFA", "GFA"),
            'META': os.getenv("SHEET_NAME_META", "메타"),
            'GOOGLE': os.getenv("SHEET_NAME_GOOGLE", "구글"),
            'KAKAO': os.getenv("SHEET_NAME_KAKAO", "카카오"),
            'TIKTOK': os.getenv("SHEET_NAME_TIKTOK", "틱톡")
        }

        # 모든 시트의 데이터를 저장할 리스트
        all_data = []

        # 각 시트에서 데이터 가져오기
        for media, sheet_name in sheet_names.items():
            df = self.fetch_sheet_data(sheet_name)
            if not df.empty:
                all_data.append(df)

        # 모든 데이터를 하나의 DataFrame으로 합치기
        if all_data:
            combined_df = pd.concat(all_data, ignore_index=True)
            return combined_df
        else:
            return pd.DataFrame()


def fetch_all_data():
    """
    노션과 구글 스프레드시트의 모든 데이터를 가져오는 메인 함수

    Returns:
        dict: 다음 키를 포함하는 딕셔너리
            - 'subscription': 구독료 데이터 (DataFrame)
            - 'preparing': 준비중 금액 데이터 (DataFrame)
            - 'media': 매체별 취급고 데이터 (DataFrame)
    """
    print("데이터 가져오기 시작...")

    # 노션 데이터 가져오기
    print("노션 데이터 조회 중...")
    notion_fetcher = NotionDataFetcher()
    subscription_df = notion_fetcher.get_subscription_data()
    preparing_df = notion_fetcher.get_preparing_data()

    print(f"구독료 데이터: {len(subscription_df)}개 행")
    print(f"준비중 데이터: {len(preparing_df)}개 행")

    # 구글 스프레드시트 데이터 가져오기
    print("구글 스프레드시트 데이터 조회 중...")
    sheets_fetcher = GoogleSheetsDataFetcher()
    media_df = sheets_fetcher.get_all_media_data()

    print(f"매체 데이터: {len(media_df)}개 행")

    print("데이터 가져오기 완료!")

    # 결과 반환
    return {
        'subscription': subscription_df,
        'preparing': preparing_df,
        'media': media_df
    }


# 이 파일을 직접 실행할 때만 아래 코드 실행
if __name__ == "__main__":
    # 테스트용 코드
    data = fetch_all_data()

    print("\n=== 구독료 데이터 샘플 ===")
    print(data['subscription'].head())

    print("\n=== 준비중 데이터 샘플 ===")
    print(data['preparing'].head())

    print("\n=== 매체 데이터 샘플 ===")
    print(data['media'].head())
