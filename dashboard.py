"""
dashboard.py
Streamlit을 사용한 광고 통합 대시보드

이 파일은 다음 기능을 제공합니다:
1. KPI 카드 표시 (구독료 합계, 준비중 합계, 취급고 합계, 목표 달성률)
2. 주차별/월별 추이 그래프
3. 매체별 취급고 분석 차트
4. 게이지 차트로 목표 달성률 표시
5. 인터랙티브 데이터 테이블
"""

import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from dotenv import load_dotenv
from fetch_data import fetch_all_data

# 환경변수 로드
load_dotenv()

# 페이지 설정 (브라우저 탭 제목, 레이아웃 등)
st.set_page_config(
    page_title=os.getenv("DASHBOARD_TITLE", "광고 통합 대시보드"),
    page_icon="📊",
    layout="wide",  # 넓은 레이아웃 사용
    initial_sidebar_state="expanded"  # 사이드바 기본으로 펼침
)


def format_currency(amount):
    """
    숫자를 통화 형식으로 변환 (천 단위 콤마 추가)

    Args:
        amount (float): 금액

    Returns:
        str: 포맷된 문자열 (예: "1,000,000원")
    """
    try:
        return f"{amount:,.0f}원"
    except:
        return "0원"


def calculate_week_number(date_str):
    """
    날짜 문자열을 받아 주차 번호를 계산

    Args:
        date_str (str): 날짜 문자열 (예: "2024-01-15")

    Returns:
        str: 주차 문자열 (예: "2024-W03")
    """
    try:
        date_obj = pd.to_datetime(date_str)
        # ISO 주차 번호 계산 (월요일 기준)
        year, week, _ = date_obj.isocalendar()
        return f"{year}-W{week:02d}"
    except:
        return ""


def calculate_month(date_str):
    """
    날짜 문자열을 받아 년-월 형식으로 변환

    Args:
        date_str (str): 날짜 문자열

    Returns:
        str: 년-월 문자열 (예: "2024-01")
    """
    try:
        date_obj = pd.to_datetime(date_str)
        return date_obj.strftime("%Y-%m")
    except:
        return ""


def create_gauge_chart(value, max_value, title):
    """
    게이지 차트 생성 (목표 달성률 표시용)

    Args:
        value (float): 현재 값
        max_value (float): 목표 값
        title (str): 차트 제목

    Returns:
        plotly.graph_objects.Figure: 게이지 차트 객체
    """
    # 달성률 계산 (백분율)
    percentage = (value / max_value * 100) if max_value > 0 else 0

    # 게이지 차트 생성
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=percentage,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': title, 'font': {'size': 24}},
        delta={'reference': 100, 'suffix': '%'},
        gauge={
            'axis': {'range': [None, 150], 'ticksuffix': '%'},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 50], 'color': "lightgray"},
                {'range': [50, 80], 'color': "lightyellow"},
                {'range': [80, 100], 'color': "lightgreen"},
                {'range': [100, 150], 'color': "lightblue"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 100
            }
        }
    ))

    fig.update_layout(height=300)
    return fig


def display_kpi_cards(subscription_total, preparing_total, media_total, target):
    """
    상단에 주요 KPI 지표를 카드 형식으로 표시

    Args:
        subscription_total (float): 구독료 합계
        preparing_total (float): 준비중 금액 합계
        media_total (float): 취급고 합계
        target (float): 월간 목표 금액
    """
    # 4개의 컬럼 생성 (화면을 4등분)
    col1, col2, col3, col4 = st.columns(4)

    # 컬럼 1: 구독료 합계
    with col1:
        st.metric(
            label="💰 구독료 합계",
            value=format_currency(subscription_total),
            delta=None  # 변화량 표시 (필요시 추가 가능)
        )

    # 컬럼 2: 준비중 금액 합계
    with col2:
        st.metric(
            label="⏳ 준비중 합계",
            value=format_currency(preparing_total),
            delta=None
        )

    # 컬럼 3: 취급고 합계
    with col3:
        st.metric(
            label="📈 취급고 합계",
            value=format_currency(media_total),
            delta=None
        )

    # 컬럼 4: 목표 달성률
    with col4:
        total_revenue = subscription_total + preparing_total + media_total
        achievement_rate = (total_revenue / target * 100) if target > 0 else 0
        st.metric(
            label="🎯 목표 달성률",
            value=f"{achievement_rate:.1f}%",
            delta=f"목표: {format_currency(target)}"
        )


def plot_weekly_revenue_trend(subscription_df, preparing_df):
    """
    주차별 구독료 + 준비중 금액 추이 그래프

    Args:
        subscription_df (pd.DataFrame): 구독료 데이터
        preparing_df (pd.DataFrame): 준비중 금액 데이터

    Returns:
        plotly.graph_objects.Figure: 주차별 추이 그래프
    """
    # 데이터 전처리
    # 실제 데이터베이스 컬럼명에 맞게 수정 필요 (예시: '시작일', '금액' 등)

    weekly_data = []

    # 구독료 데이터 주차별 집계
    if not subscription_df.empty and '시작일' in subscription_df.columns and '금액' in subscription_df.columns:
        subscription_df['주차'] = subscription_df['시작일'].apply(calculate_week_number)
        weekly_subscription = subscription_df.groupby('주차')['금액'].sum().reset_index()
        weekly_subscription.columns = ['주차', '구독료']
        weekly_data.append(weekly_subscription)

    # 준비중 데이터 주차별 집계
    if not preparing_df.empty and '시작일' in preparing_df.columns and '금액' in preparing_df.columns:
        preparing_df['주차'] = preparing_df['시작일'].apply(calculate_week_number)
        weekly_preparing = preparing_df.groupby('주차')['금액'].sum().reset_index()
        weekly_preparing.columns = ['주차', '준비중']
        weekly_data.append(weekly_preparing)

    # 데이터 병합
    if weekly_data:
        if len(weekly_data) == 2:
            weekly_combined = pd.merge(
                weekly_data[0],
                weekly_data[1],
                on='주차',
                how='outer'
            ).fillna(0)
        else:
            weekly_combined = weekly_data[0]
    else:
        # 샘플 데이터 생성 (실제 데이터가 없을 때)
        weekly_combined = pd.DataFrame({
            '주차': ['2024-W01', '2024-W02', '2024-W03', '2024-W04'],
            '구독료': [10000000, 12000000, 11000000, 13000000],
            '준비중': [5000000, 6000000, 5500000, 7000000]
        })

    # 그래프 생성 (막대 그래프)
    fig = go.Figure()

    if '구독료' in weekly_combined.columns:
        fig.add_trace(go.Bar(
            x=weekly_combined['주차'],
            y=weekly_combined['구독료'],
            name='구독료',
            marker_color='#1f77b4'
        ))

    if '준비중' in weekly_combined.columns:
        fig.add_trace(go.Bar(
            x=weekly_combined['주차'],
            y=weekly_combined['준비중'],
            name='준비중',
            marker_color='#ff7f0e'
        ))

    fig.update_layout(
        title='주차별 구독료 + 준비중 금액 추이',
        xaxis_title='주차',
        yaxis_title='금액 (원)',
        barmode='stack',  # 막대를 쌓아서 표시
        hovermode='x unified',
        height=400
    )

    return fig


def plot_weekly_media_trend(media_df):
    """
    주차별 매체별 취급고 추이 그래프

    Args:
        media_df (pd.DataFrame): 매체 데이터

    Returns:
        plotly.graph_objects.Figure: 주차별 매체 취급고 그래프
    """
    # 데이터 전처리
    # 실제 데이터베이스 컬럼명에 맞게 수정 필요 (예시: '날짜', '취급고' 등)

    if not media_df.empty and '날짜' in media_df.columns and '취급고' in media_df.columns and '매체' in media_df.columns:
        media_df['주차'] = media_df['날짜'].apply(calculate_week_number)
        weekly_media = media_df.groupby(['주차', '매체'])['취급고'].sum().reset_index()
    else:
        # 샘플 데이터 생성
        weekly_media = pd.DataFrame({
            '주차': ['2024-W01', '2024-W01', '2024-W01', '2024-W02', '2024-W02', '2024-W02'],
            '매체': ['GFA', '메타', '구글', 'GFA', '메타', '구글'],
            '취급고': [15000000, 12000000, 10000000, 17000000, 13000000, 11000000]
        })

    # 선 그래프 생성
    fig = px.line(
        weekly_media,
        x='주차',
        y='취급고',
        color='매체',
        markers=True,
        title='주차별 매체별 취급고 추이'
    )

    fig.update_layout(
        xaxis_title='주차',
        yaxis_title='취급고 (원)',
        hovermode='x unified',
        height=400
    )

    return fig


def plot_monthly_revenue_trend(subscription_df, preparing_df):
    """
    월별 구독료 + 준비중 금액 추이 그래프

    Args:
        subscription_df (pd.DataFrame): 구독료 데이터
        preparing_df (pd.DataFrame): 준비중 금액 데이터

    Returns:
        plotly.graph_objects.Figure: 월별 추이 그래프
    """
    monthly_data = []

    # 구독료 데이터 월별 집계
    if not subscription_df.empty and '시작일' in subscription_df.columns and '금액' in subscription_df.columns:
        subscription_df['월'] = subscription_df['시작일'].apply(calculate_month)
        monthly_subscription = subscription_df.groupby('월')['금액'].sum().reset_index()
        monthly_subscription.columns = ['월', '구독료']
        monthly_data.append(monthly_subscription)

    # 준비중 데이터 월별 집계
    if not preparing_df.empty and '시작일' in preparing_df.columns and '금액' in preparing_df.columns:
        preparing_df['월'] = preparing_df['시작일'].apply(calculate_month)
        monthly_preparing = preparing_df.groupby('월')['금액'].sum().reset_index()
        monthly_preparing.columns = ['월', '준비중']
        monthly_data.append(monthly_preparing)

    # 데이터 병합
    if monthly_data:
        if len(monthly_data) == 2:
            monthly_combined = pd.merge(
                monthly_data[0],
                monthly_data[1],
                on='월',
                how='outer'
            ).fillna(0)
        else:
            monthly_combined = monthly_data[0]
    else:
        # 샘플 데이터
        monthly_combined = pd.DataFrame({
            '월': ['2024-01', '2024-02', '2024-03'],
            '구독료': [40000000, 45000000, 48000000],
            '준비중': [20000000, 22000000, 24000000]
        })

    # 그래프 생성
    fig = go.Figure()

    if '구독료' in monthly_combined.columns:
        fig.add_trace(go.Bar(
            x=monthly_combined['월'],
            y=monthly_combined['구독료'],
            name='구독료',
            marker_color='#2ca02c'
        ))

    if '준비중' in monthly_combined.columns:
        fig.add_trace(go.Bar(
            x=monthly_combined['월'],
            y=monthly_combined['준비중'],
            name='준비중',
            marker_color='#d62728'
        ))

    fig.update_layout(
        title='월별 구독료 + 준비중 금액 추이',
        xaxis_title='월',
        yaxis_title='금액 (원)',
        barmode='group',  # 막대를 나란히 표시
        hovermode='x unified',
        height=400
    )

    return fig


def plot_monthly_media_trend(media_df):
    """
    월별 매체별 취급고 추이 그래프

    Args:
        media_df (pd.DataFrame): 매체 데이터

    Returns:
        plotly.graph_objects.Figure: 월별 매체 취급고 그래프
    """
    if not media_df.empty and '날짜' in media_df.columns and '취급고' in media_df.columns and '매체' in media_df.columns:
        media_df['월'] = media_df['날짜'].apply(calculate_month)
        monthly_media = media_df.groupby(['월', '매체'])['취급고'].sum().reset_index()
    else:
        # 샘플 데이터
        monthly_media = pd.DataFrame({
            '월': ['2024-01', '2024-01', '2024-02', '2024-02'],
            '매체': ['GFA', '메타', 'GFA', '메타'],
            '취급고': [60000000, 50000000, 65000000, 55000000]
        })

    # 막대 그래프 생성
    fig = px.bar(
        monthly_media,
        x='월',
        y='취급고',
        color='매체',
        title='월별 매체별 취급고',
        barmode='group'
    )

    fig.update_layout(
        xaxis_title='월',
        yaxis_title='취급고 (원)',
        hovermode='x unified',
        height=400
    )

    return fig


def display_data_table(df, title):
    """
    데이터 테이블 표시 (필터링 및 정렬 가능)

    Args:
        df (pd.DataFrame): 표시할 데이터프레임
        title (str): 테이블 제목
    """
    st.subheader(title)

    if df.empty:
        st.info("표시할 데이터가 없습니다.")
        return

    # 데이터 테이블 표시 (Streamlit 기본 테이블)
    st.dataframe(
        df,
        use_container_width=True,  # 컨테이너 너비에 맞춤
        height=400  # 테이블 높이
    )

    # CSV 다운로드 버튼
    csv = df.to_csv(index=False, encoding='utf-8-sig')
    st.download_button(
        label="📥 CSV로 다운로드",
        data=csv,
        file_name=f"{title}_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )


def main():
    """
    메인 대시보드 함수
    """
    # 대시보드 제목
    st.title("📊 " + os.getenv("DASHBOARD_TITLE", "광고 통합 대시보드"))

    # 사이드바 설정
    with st.sidebar:
        st.header("⚙️ 설정")

        # 새로고침 버튼
        if st.button("🔄 데이터 새로고침", use_container_width=True):
            st.cache_data.clear()  # 캐시 초기화
            st.rerun()  # 페이지 재실행

        st.markdown("---")

        # 월간 목표 설정
        monthly_target = st.number_input(
            "월간 목표 (원)",
            min_value=0,
            value=int(os.getenv("MONTHLY_TARGET", 100000000)),
            step=10000000,
            format="%d"
        )

        st.markdown("---")
        st.caption("💡 팁: 차트를 클릭하거나 드래그하여 상호작용할 수 있습니다.")

    # 데이터 로딩 (캐싱 사용 - 동일한 요청은 다시 계산하지 않음)
    @st.cache_data(ttl=600)  # 10분간 캐시 유지
    def load_data():
        """데이터 로딩 함수 (캐싱됨)"""
        return fetch_all_data()

    # 로딩 표시
    with st.spinner("데이터를 불러오는 중..."):
        try:
            data = load_data()
            subscription_df = data['subscription']
            preparing_df = data['preparing']
            media_df = data['media']

            # 합계 계산
            # 실제 컬럼명에 맞게 수정 필요
            subscription_total = subscription_df['금액'].sum() if not subscription_df.empty and '금액' in subscription_df.columns else 0
            preparing_total = preparing_df['금액'].sum() if not preparing_df.empty and '금액' in preparing_df.columns else 0
            media_total = media_df['취급고'].sum() if not media_df.empty and '취급고' in media_df.columns else 0

        except Exception as e:
            st.error(f"데이터 로딩 중 오류가 발생했습니다: {e}")
            st.info("샘플 데이터로 대시보드를 표시합니다.")

            # 샘플 데이터 생성
            subscription_total = 50000000
            preparing_total = 25000000
            media_total = 75000000
            subscription_df = pd.DataFrame()
            preparing_df = pd.DataFrame()
            media_df = pd.DataFrame()

    # KPI 카드 표시
    display_kpi_cards(subscription_total, preparing_total, media_total, monthly_target)

    st.markdown("---")

    # 게이지 차트 (목표 달성률)
    st.subheader("🎯 목표 달성률")
    total_revenue = subscription_total + preparing_total + media_total
    gauge_chart = create_gauge_chart(total_revenue, monthly_target, "현재 달성률")
    st.plotly_chart(gauge_chart, use_container_width=True)

    st.markdown("---")

    # 주차별 분석
    st.header("📅 주차별 분석")
    col1, col2 = st.columns(2)

    with col1:
        weekly_revenue_chart = plot_weekly_revenue_trend(subscription_df, preparing_df)
        st.plotly_chart(weekly_revenue_chart, use_container_width=True)

    with col2:
        weekly_media_chart = plot_weekly_media_trend(media_df)
        st.plotly_chart(weekly_media_chart, use_container_width=True)

    st.markdown("---")

    # 월별 분석
    st.header("📆 월별 분석")
    col1, col2 = st.columns(2)

    with col1:
        monthly_revenue_chart = plot_monthly_revenue_trend(subscription_df, preparing_df)
        st.plotly_chart(monthly_revenue_chart, use_container_width=True)

    with col2:
        monthly_media_chart = plot_monthly_media_trend(media_df)
        st.plotly_chart(monthly_media_chart, use_container_width=True)

    st.markdown("---")

    # 데이터 테이블
    st.header("📋 상세 데이터")

    # 탭으로 각 데이터 표시
    tab1, tab2, tab3 = st.tabs(["구독료 데이터", "준비중 데이터", "매체 데이터"])

    with tab1:
        display_data_table(subscription_df, "구독료 데이터")

    with tab2:
        display_data_table(preparing_df, "준비중 데이터")

    with tab3:
        display_data_table(media_df, "매체별 취급고 데이터")

    # 푸터
    st.markdown("---")
    st.caption(f"마지막 업데이트: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")


# 애플리케이션 실행
if __name__ == "__main__":
    main()
