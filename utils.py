"""
유틸리티 함수 모듈
데이터 처리 및 시각화에 사용되는 헬퍼 함수들
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Tuple


def format_currency(amount: float) -> str:
    """
    금액을 한국어 형식으로 포맷팅

    Args:
        amount: 금액 (원)

    Returns:
        str: 포맷팅된 금액 문자열
    """
    if pd.isna(amount):
        return "0원"

    if amount >= 100000000:  # 1억 이상
        return f"{amount / 100000000:.1f}억원"
    elif amount >= 10000:  # 1만 이상
        return f"{amount / 10000:.0f}만원"
    else:
        return f"{int(amount):,}원"


def format_percentage(value: float) -> str:
    """
    퍼센트 포맷팅

    Args:
        value: 퍼센트 값

    Returns:
        str: 포맷팅된 퍼센트 문자열
    """
    if pd.isna(value):
        return "0%"
    return f"{value:.1f}%"


def aggregate_by_week(df: pd.DataFrame, date_col: str, value_cols: list) -> pd.DataFrame:
    """
    데이터를 주차별로 집계

    Args:
        df: 원본 데이터프레임
        date_col: 날짜 컬럼명
        value_cols: 집계할 값 컬럼 리스트

    Returns:
        pd.DataFrame: 주차별 집계 데이터
    """
    if df.empty:
        return pd.DataFrame()

    df = df.copy()

    # 날짜 컬럼이 datetime 타입이 아니면 변환
    if not pd.api.types.is_datetime64_any_dtype(df[date_col]):
        df[date_col] = pd.to_datetime(df[date_col])

    # 주차 컬럼 추가 (월요일 시작)
    df['주차'] = df[date_col].dt.to_period('W-MON').dt.start_time

    # 주차별 집계
    agg_dict = {col: 'sum' for col in value_cols if col in df.columns}
    weekly_df = df.groupby('주차').agg(agg_dict).reset_index()

    return weekly_df


def aggregate_by_month(df: pd.DataFrame, date_col: str, value_cols: list) -> pd.DataFrame:
    """
    데이터를 월별로 집계

    Args:
        df: 원본 데이터프레임
        date_col: 날짜 컬럼명
        value_cols: 집계할 값 컬럼 리스트

    Returns:
        pd.DataFrame: 월별 집계 데이터
    """
    if df.empty:
        return pd.DataFrame()

    df = df.copy()

    # 날짜 컬럼이 datetime 타입이 아니면 변환
    if not pd.api.types.is_datetime64_any_dtype(df[date_col]):
        df[date_col] = pd.to_datetime(df[date_col])

    # 연월 컬럼 추가
    df['연월'] = df[date_col].dt.to_period('M').dt.start_time

    # 월별 집계
    agg_dict = {col: 'sum' for col in value_cols if col in df.columns}
    monthly_df = df.groupby('연월').agg(agg_dict).reset_index()

    return monthly_df


def calculate_achievement_rate(current: float, target: float) -> float:
    """
    목표 달성률 계산

    Args:
        current: 현재 값
        target: 목표 값

    Returns:
        float: 달성률 (%)
    """
    if target == 0:
        return 0.0
    return (current / target) * 100


def get_date_range_text(df: pd.DataFrame, date_col: str) -> str:
    """
    데이터의 날짜 범위를 텍스트로 반환

    Args:
        df: 데이터프레임
        date_col: 날짜 컬럼명

    Returns:
        str: 날짜 범위 텍스트
    """
    if df.empty or date_col not in df.columns:
        return "데이터 없음"

    df = df.copy()
    if not pd.api.types.is_datetime64_any_dtype(df[date_col]):
        df[date_col] = pd.to_datetime(df[date_col])

    min_date = df[date_col].min()
    max_date = df[date_col].max()

    return f"{min_date.strftime('%Y-%m-%d')} ~ {max_date.strftime('%Y-%m-%d')}"


def prepare_notion_data_for_dashboard(notion_df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """
    노션 데이터를 대시보드용으로 가공

    Args:
        notion_df: 원본 노션 데이터프레임

    Returns:
        Dict: 일별, 주차별, 월별 데이터를 포함하는 딕셔너리
    """
    if notion_df.empty:
        return {
            'daily': pd.DataFrame(),
            'weekly': pd.DataFrame(),
            'monthly': pd.DataFrame()
        }

    # 날짜별 합계 계산
    daily_df = notion_df.groupby('날짜').agg({
        '구독료': 'sum',
        '준비중': 'sum',
        '합계': 'sum'
    }).reset_index()

    # 주차별 집계
    weekly_df = aggregate_by_week(daily_df, '날짜', ['구독료', '준비중', '합계'])

    # 월별 집계
    monthly_df = aggregate_by_month(daily_df, '날짜', ['구독료', '준비중', '합계'])

    return {
        'daily': daily_df,
        'weekly': weekly_df,
        'monthly': monthly_df
    }


def prepare_google_sheets_data_for_dashboard(google_df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """
    구글 시트 데이터를 대시보드용으로 가공

    Args:
        google_df: 원본 구글 시트 데이터프레임

    Returns:
        Dict: 일별, 주차별, 월별 데이터를 포함하는 딕셔너리
    """
    if google_df.empty:
        return {
            'daily': pd.DataFrame(),
            'weekly': pd.DataFrame(),
            'monthly': pd.DataFrame()
        }

    # 일별 매체별 데이터
    daily_df = google_df.groupby(['날짜', '매체']).agg({
        '취급고': 'sum'
    }).reset_index()

    # 일별 전체 합계
    daily_total = google_df.groupby('날짜').agg({
        '취급고': 'sum'
    }).reset_index()

    # 주차별 집계 (매체별)
    google_df_copy = google_df.copy()
    google_df_copy['주차'] = pd.to_datetime(google_df_copy['날짜']).dt.to_period('W-MON').dt.start_time
    weekly_df = google_df_copy.groupby(['주차', '매체']).agg({
        '취급고': 'sum'
    }).reset_index()

    # 월별 집계 (매체별)
    google_df_copy['연월'] = pd.to_datetime(google_df_copy['날짜']).dt.to_period('M').dt.start_time
    monthly_df = google_df_copy.groupby(['연월', '매체']).agg({
        '취급고': 'sum'
    }).reset_index()

    return {
        'daily': daily_df,
        'daily_total': daily_total,
        'weekly': weekly_df,
        'monthly': monthly_df
    }


def get_kpi_metrics(notion_data: Dict[str, pd.DataFrame],
                    google_data: Dict[str, pd.DataFrame],
                    monthly_target: float) -> Dict[str, float]:
    """
    KPI 지표 계산

    Args:
        notion_data: 가공된 노션 데이터
        google_data: 가공된 구글 시트 데이터
        monthly_target: 월간 목표 금액

    Returns:
        Dict: KPI 지표 딕셔너리
    """
    # 전체 구독료 합계
    total_subscription = 0
    if not notion_data['daily'].empty and '구독료' in notion_data['daily'].columns:
        total_subscription = notion_data['daily']['구독료'].sum()

    # 전체 준비중 합계
    total_preparing = 0
    if not notion_data['daily'].empty and '준비중' in notion_data['daily'].columns:
        total_preparing = notion_data['daily']['준비중'].sum()

    # 전체 취급고 합계
    total_spending = 0
    if 'daily_total' in google_data and not google_data['daily_total'].empty:
        total_spending = google_data['daily_total']['취급고'].sum()

    # 전체 합계 (구독료 + 준비중)
    total_amount = total_subscription + total_preparing

    # 목표 달성률
    achievement_rate = calculate_achievement_rate(total_amount, monthly_target)

    return {
        'total_subscription': total_subscription,
        'total_preparing': total_preparing,
        'total_spending': total_spending,
        'total_amount': total_amount,
        'achievement_rate': achievement_rate,
        'monthly_target': monthly_target
    }


def get_week_label(date: pd.Timestamp) -> str:
    """
    날짜를 주차 레이블로 변환

    Args:
        date: 날짜

    Returns:
        str: 주차 레이블 (예: "1월 1주차")
    """
    month = date.month
    week_of_month = (date.day - 1) // 7 + 1
    return f"{month}월 {week_of_month}주차"


def get_month_label(date: pd.Timestamp) -> str:
    """
    날짜를 월 레이블로 변환

    Args:
        date: 날짜

    Returns:
        str: 월 레이블 (예: "2025년 1월")
    """
    return f"{date.year}년 {date.month}월"
