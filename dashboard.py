"""
광고 대시보드 메인 애플리케이션
Streamlit 기반 웹 대시보드
"""

import os
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
from dotenv import load_dotenv

# 로컬 모듈 임포트
from fetch_data import fetch_all_data
from utils import (
    format_currency,
    format_percentage,
    prepare_notion_data_for_dashboard,
    prepare_google_sheets_data_for_dashboard,
    get_kpi_metrics,
    get_date_range_text,
    get_week_label,
    get_month_label
)

# 환경 변수 로드
load_dotenv()

# 페이지 설정
st.set_page_config(
    page_title="광고 대시보드",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS 스타일
st.markdown("""
    <style>
    .main {
        padding: 0rem 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 2px 2px 10px rgba(0,0,0,0.1);
    }
    h1 {
        color: #1f77b4;
    }
    .stMetric {
        background-color: white;
        padding: 15px;
        border-radius: 8px;
        box-shadow: 1px 1px 5px rgba(0,0,0,0.05);
    }
    </style>
    """, unsafe_allow_html=True)


@st.cache_data(ttl=1800)  # 30분 캐시
def load_data():
    """데이터 로드 및 캐싱"""
    return fetch_all_data()


def create_gauge_chart(value: float, max_value: float, title: str) -> go.Figure:
    """
    게이지 차트 생성

    Args:
        value: 현재 값
        max_value: 최대 값
        title: 차트 제목

    Returns:
        plotly Figure 객체
    """
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=value,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': title, 'font': {'size': 24}},
        delta={'reference': max_value, 'increasing': {'color': "green"}},
        gauge={
            'axis': {'range': [None, max_value], 'tickformat': '.0%'},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, max_value * 0.5], 'color': "lightgray"},
                {'range': [max_value * 0.5, max_value * 0.8], 'color': "gray"},
                {'range': [max_value * 0.8, max_value], 'color': "lightgreen"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 100
            }
        }
    ))

    fig.update_layout(
        height=300,
        margin=dict(l=20, r=20, t=60, b=20)
    )

    return fig


def create_line_chart(df: pd.DataFrame, x_col: str, y_cols: list, title: str) -> go.Figure:
    """
    선 그래프 생성

    Args:
        df: 데이터프레임
        x_col: X축 컬럼명
        y_cols: Y축 컬럼명 리스트
        title: 차트 제목

    Returns:
        plotly Figure 객체
    """
    fig = go.Figure()

    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']

    for idx, col in enumerate(y_cols):
        if col in df.columns:
            fig.add_trace(go.Scatter(
                x=df[x_col],
                y=df[col],
                mode='lines+markers',
                name=col,
                line=dict(color=colors[idx % len(colors)], width=3),
                marker=dict(size=8)
            ))

    fig.update_layout(
        title=title,
        xaxis_title="날짜",
        yaxis_title="금액 (원)",
        hovermode='x unified',
        height=400,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )

    return fig


def create_stacked_area_chart(df: pd.DataFrame, x_col: str, category_col: str,
                               value_col: str, title: str) -> go.Figure:
    """
    적층 영역 그래프 생성

    Args:
        df: 데이터프레임
        x_col: X축 컬럼명
        category_col: 카테고리 컬럼명
        value_col: 값 컬럼명
        title: 차트 제목

    Returns:
        plotly Figure 객체
    """
    fig = go.Figure()

    categories = df[category_col].unique()
    colors = px.colors.qualitative.Set2

    for idx, category in enumerate(categories):
        category_df = df[df[category_col] == category]
        fig.add_trace(go.Scatter(
            x=category_df[x_col],
            y=category_df[value_col],
            mode='lines',
            name=category,
            stackgroup='one',
            fillcolor=colors[idx % len(colors)],
            line=dict(width=0.5, color=colors[idx % len(colors)])
        ))

    fig.update_layout(
        title=title,
        xaxis_title="날짜",
        yaxis_title="취급고 (원)",
        hovermode='x unified',
        height=400,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )

    return fig


def create_bar_chart(df: pd.DataFrame, x_col: str, y_cols: list, title: str) -> go.Figure:
    """
    막대 그래프 생성

    Args:
        df: 데이터프레임
        x_col: X축 컬럼명
        y_cols: Y축 컬럼명 리스트
        title: 차트 제목

    Returns:
        plotly Figure 객체
    """
    fig = go.Figure()

    colors = ['#1f77b4', '#ff7f0e', '#2ca02c']

    for idx, col in enumerate(y_cols):
        if col in df.columns:
            fig.add_trace(go.Bar(
                x=df[x_col],
                y=df[col],
                name=col,
                marker_color=colors[idx % len(colors)]
            ))

    fig.update_layout(
        title=title,
        xaxis_title="월",
        yaxis_title="금액 (원)",
        barmode='group',
        height=400,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )

    return fig


def create_grouped_bar_chart(df: pd.DataFrame, x_col: str, category_col: str,
                              value_col: str, title: str) -> go.Figure:
    """
    그룹 막대 그래프 생성

    Args:
        df: 데이터프레임
        x_col: X축 컬럼명
        category_col: 카테고리 컬럼명
        value_col: 값 컬럼명
        title: 차트 제목

    Returns:
        plotly Figure 객체
    """
    fig = go.Figure()

    categories = df[category_col].unique()
    colors = px.colors.qualitative.Set2

    for idx, category in enumerate(categories):
        category_df = df[df[category_col] == category]
        fig.add_trace(go.Bar(
            x=category_df[x_col],
            y=category_df[value_col],
            name=category,
            marker_color=colors[idx % len(colors)]
        ))

    fig.update_layout(
        title=title,
        xaxis_title="월",
        yaxis_title="취급고 (원)",
        barmode='group',
        height=400,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )

    return fig


def main():
    """메인 대시보드 애플리케이션"""

    # 헤더
    st.title("📊 광고 대시보드")
    st.markdown("노션 및 구글 스프레드시트 데이터 통합 분석")

    # 사이드바
    with st.sidebar:
        st.header("⚙️ 설정")

        # 월간 목표 설정
        monthly_target = st.number_input(
            "월간 목표 금액 (원)",
            min_value=0,
            value=int(os.getenv('MONTHLY_TARGET', 100000000)),
            step=10000000,
            format="%d"
        )

        st.markdown("---")

        # 새로고침 버튼
        if st.button("🔄 데이터 새로고침", use_container_width=True):
            st.cache_data.clear()
            st.rerun()

        st.markdown("---")

        # 정보
        st.info("""
        **데이터 소스:**
        - 노션 데이터베이스
        - 구글 스프레드시트

        **업데이트 주기:**
        - 자동: 30분마다
        - 수동: 새로고침 버튼 클릭
        """)

        st.markdown("---")
        st.caption(f"마지막 업데이트: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # 데이터 로드
    with st.spinner("📥 데이터를 불러오는 중..."):
        try:
            data = load_data()
            notion_df = data['notion']
            google_df = data['google_sheets']

            # 데이터 가공
            notion_processed = prepare_notion_data_for_dashboard(notion_df)
            google_processed = prepare_google_sheets_data_for_dashboard(google_df)

            # KPI 계산
            kpi = get_kpi_metrics(notion_processed, google_processed, monthly_target)

        except Exception as e:
            st.error(f"❌ 데이터 로드 실패: {str(e)}")
            st.stop()

    # KPI 카드 섹션
    st.header("📈 주요 지표 (KPI)")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="💰 전체 구독료",
            value=format_currency(kpi['total_subscription']),
            delta=None
        )

    with col2:
        st.metric(
            label="⏳ 전체 준비중",
            value=format_currency(kpi['total_preparing']),
            delta=None
        )

    with col3:
        st.metric(
            label="🎯 전체 취급고",
            value=format_currency(kpi['total_spending']),
            delta=None
        )

    with col4:
        achievement_rate = kpi['achievement_rate']
        st.metric(
            label="📊 목표 달성률",
            value=format_percentage(achievement_rate),
            delta=f"목표: {format_currency(monthly_target)}"
        )

    st.markdown("---")

    # 목표 달성률 게이지 차트
    st.header("🎯 목표 달성률")
    gauge_fig = create_gauge_chart(
        value=achievement_rate,
        max_value=100,
        title="목표 달성률 (%)"
    )
    st.plotly_chart(gauge_fig, use_container_width=True)

    st.markdown("---")

    # 주차별 그래프
    st.header("📅 주차별 분석")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("구독료 + 준비중 추이")
        if not notion_processed['weekly'].empty:
            weekly_fig = create_line_chart(
                df=notion_processed['weekly'],
                x_col='주차',
                y_cols=['구독료', '준비중', '합계'],
                title="주차별 구독료 및 준비중 금액"
            )
            st.plotly_chart(weekly_fig, use_container_width=True)
        else:
            st.info("주차별 데이터가 없습니다.")

    with col2:
        st.subheader("매체별 취급고 추이")
        if not google_processed['weekly'].empty:
            weekly_media_fig = create_stacked_area_chart(
                df=google_processed['weekly'],
                x_col='주차',
                category_col='매체',
                value_col='취급고',
                title="주차별 매체별 취급고"
            )
            st.plotly_chart(weekly_media_fig, use_container_width=True)
        else:
            st.info("주차별 매체 데이터가 없습니다.")

    st.markdown("---")

    # 월별 그래프
    st.header("📆 월별 분석")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("월별 구독료 + 준비중")
        if not notion_processed['monthly'].empty:
            # 월 레이블 추가
            notion_processed['monthly']['월'] = notion_processed['monthly']['연월'].apply(
                lambda x: get_month_label(x)
            )
            monthly_fig = create_bar_chart(
                df=notion_processed['monthly'],
                x_col='월',
                y_cols=['구독료', '준비중', '합계'],
                title="월별 구독료 및 준비중 금액"
            )
            st.plotly_chart(monthly_fig, use_container_width=True)
        else:
            st.info("월별 데이터가 없습니다.")

    with col2:
        st.subheader("월별 매체별 취급고")
        if not google_processed['monthly'].empty:
            # 월 레이블 추가
            google_processed['monthly']['월'] = google_processed['monthly']['연월'].apply(
                lambda x: get_month_label(x)
            )
            monthly_media_fig = create_grouped_bar_chart(
                df=google_processed['monthly'],
                x_col='월',
                category_col='매체',
                value_col='취급고',
                title="월별 매체별 취급고"
            )
            st.plotly_chart(monthly_media_fig, use_container_width=True)
        else:
            st.info("월별 매체 데이터가 없습니다.")

    st.markdown("---")

    # 원본 데이터 테이블
    st.header("📋 원본 데이터")

    tab1, tab2 = st.tabs(["노션 데이터", "구글 시트 데이터"])

    with tab1:
        st.subheader("노션 구독료 데이터")
        if not notion_df.empty:
            st.info(f"📅 데이터 기간: {get_date_range_text(notion_df, '날짜')}")

            # 필터링 옵션
            col1, col2 = st.columns(2)

            with col1:
                if '광고주' in notion_df.columns:
                    advertisers = ['전체'] + sorted(notion_df['광고주'].unique().tolist())
                    selected_advertiser = st.selectbox("광고주 선택", advertisers)

            with col2:
                if '날짜' in notion_df.columns:
                    date_range = st.date_input(
                        "날짜 범위",
                        value=(notion_df['날짜'].min(), notion_df['날짜'].max()),
                        key="notion_date"
                    )

            # 필터 적용
            filtered_notion = notion_df.copy()

            if selected_advertiser != '전체':
                filtered_notion = filtered_notion[
                    filtered_notion['광고주'] == selected_advertiser
                ]

            if len(date_range) == 2:
                filtered_notion = filtered_notion[
                    (filtered_notion['날짜'] >= pd.to_datetime(date_range[0])) &
                    (filtered_notion['날짜'] <= pd.to_datetime(date_range[1]))
                ]

            # 테이블 표시
            st.dataframe(
                filtered_notion,
                use_container_width=True,
                height=400
            )

            # 다운로드 버튼
            csv = filtered_notion.to_csv(index=False, encoding='utf-8-sig')
            st.download_button(
                label="📥 CSV 다운로드",
                data=csv,
                file_name=f"notion_data_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
        else:
            st.warning("노션 데이터가 없습니다.")

    with tab2:
        st.subheader("구글 시트 취급고 데이터")
        if not google_df.empty:
            st.info(f"📅 데이터 기간: {get_date_range_text(google_df, '날짜')}")

            # 필터링 옵션
            col1, col2 = st.columns(2)

            with col1:
                if '매체' in google_df.columns:
                    media_list = ['전체'] + sorted(google_df['매체'].unique().tolist())
                    selected_media = st.selectbox("매체 선택", media_list)

            with col2:
                if '날짜' in google_df.columns:
                    date_range = st.date_input(
                        "날짜 범위",
                        value=(google_df['날짜'].min(), google_df['날짜'].max()),
                        key="google_date"
                    )

            # 필터 적용
            filtered_google = google_df.copy()

            if selected_media != '전체':
                filtered_google = filtered_google[
                    filtered_google['매체'] == selected_media
                ]

            if len(date_range) == 2:
                filtered_google = filtered_google[
                    (filtered_google['날짜'] >= pd.to_datetime(date_range[0])) &
                    (filtered_google['날짜'] <= pd.to_datetime(date_range[1]))
                ]

            # 테이블 표시
            st.dataframe(
                filtered_google,
                use_container_width=True,
                height=400
            )

            # 다운로드 버튼
            csv = filtered_google.to_csv(index=False, encoding='utf-8-sig')
            st.download_button(
                label="📥 CSV 다운로드",
                data=csv,
                file_name=f"google_sheets_data_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
        else:
            st.warning("구글 시트 데이터가 없습니다.")


if __name__ == "__main__":
    main()
