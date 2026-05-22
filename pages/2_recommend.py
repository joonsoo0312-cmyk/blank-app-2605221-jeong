import math
import random
from collections import defaultdict

import streamlit as st

st.title("🎯 최종 메뉴 추천")
st.write(
    "리뷰 데이터를 분석해 메뉴와 음식점을 종합적으로 평가한 뒤, 최종 점심 메뉴를 추천합니다."
)

cuisines = ["한식", "중식", "일식", "양식"]
starting_menus = {
    "한식": ["비빔밥", "된장찌개", "불고기", "김치찌개", "제육볶음", "갈비탕", "냉면"],
    "중식": ["짜장면", "짬뽕", "탕수육", "마파두부", "볶음밥"],
    "일식": ["초밥", "라멘", "우동", "가츠동", "회덮밥"],
    "양식": ["스테이크", "파스타", "피자", "샐러드", "리조또"]
}

if "reviews" not in st.session_state:
    st.session_state.reviews = []

if "menu_items" not in st.session_state:
    st.session_state.menu_items = {key: value.copy() for key, value in starting_menus.items()}

if "last_recommendation" not in st.session_state:
    st.session_state.last_recommendation = None

if "last_recommendation_reason" not in st.session_state:
    st.session_state.last_recommendation_reason = ""


def compute_score(reviews):
    count = len(reviews)
    average = sum(r["rating"] for r in reviews) / count
    return average * 1.6 + math.log1p(count)


def build_summary(reviews):
    grouped = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for review in reviews:
        grouped[review["cuisine"]][review["restaurant"]][review["menu"]].append(review)
    return grouped


def recommend_from_reviews(reviews, selected_cuisine=None):
    grouped = build_summary(reviews)
    scored = []
    for cuisine, restaurants in grouped.items():
        if selected_cuisine and cuisine != selected_cuisine:
            continue
        for restaurant, menus in restaurants.items():
            for menu, menu_reviews in menus.items():
                score = compute_score(menu_reviews)
                avg = sum(r["rating"] for r in menu_reviews) / len(menu_reviews)
                scored.append({
                    "cuisine": cuisine,
                    "restaurant": restaurant,
                    "menu": menu,
                    "score": score,
                    "avg_rating": avg,
                    "count": len(menu_reviews),
                })
    if not scored:
        return None
    return max(scored, key=lambda item: item["score"])


def recommend_random_menu():
    all_menus = []
    for cuisine, items in st.session_state.menu_items.items():
        all_menus.extend((cuisine, item) for item in items)
    if not all_menus:
        return None
    cuisine, menu = random.choice(all_menus)
    return {
        "cuisine": cuisine,
        "restaurant": "추천 기반 없음",
        "menu": menu,
        "score": 0,
        "avg_rating": 0,
        "count": 0,
    }


st.sidebar.header("추천 옵션")
selected_cuisine = st.sidebar.selectbox("분류 필터", ["전체"] + cuisines)
show_details = st.sidebar.checkbox("추천 기준 보기", value=True)

st.write(f"**저장된 리뷰 수:** {len(st.session_state.reviews)}개")

if st.button("최종 추천 받기"):
    if st.session_state.reviews:
        cuisine_filter = None if selected_cuisine == "전체" else selected_cuisine
        best = recommend_from_reviews(st.session_state.reviews, cuisine_filter)
        if best:
            st.session_state.last_recommendation = best
            st.session_state.last_recommendation_reason = (
                "리뷰 점수와 리뷰 수를 종합한 방식으로 최종 추천을 계산했습니다."
            )
        else:
            st.session_state.last_recommendation = recommend_random_menu()
            st.session_state.last_recommendation_reason = "필터에 해당하는 리뷰가 없어서 전체 메뉴 중 랜덤으로 추천합니다."
    else:
        st.session_state.last_recommendation = recommend_random_menu()
        st.session_state.last_recommendation_reason = "리뷰가 없으므로 전체 메뉴 중 랜덤으로 추천합니다."

if st.session_state.last_recommendation:
    rec = st.session_state.last_recommendation
    st.success(
        f"추천 메뉴: {rec['cuisine']} / {rec['menu']} ({rec['restaurant']})"
    )
    st.info(st.session_state.last_recommendation_reason)
    if rec["avg_rating"] > 0:
        st.write(f"평균 별점: {rec['avg_rating']:.1f}  |  리뷰 수: {rec['count']}")

st.write("---")

if not st.session_state.reviews:
    st.warning("아직 리뷰가 없습니다. 먼저 1_review 페이지에서 리뷰를 등록하면 더 정확한 추천을 받을 수 있습니다.")
else:
    summary = build_summary(st.session_state.reviews)
    if show_details:
        st.subheader("리뷰 기반 추천 요약")
        for cuisine, restaurants in summary.items():
            if selected_cuisine != "전체" and cuisine != selected_cuisine:
                continue
            st.write(f"**{cuisine}**")
            ranking = []
            for restaurant, menus in restaurants.items():
                for menu, menu_reviews in menus.items():
                    avg_rating = sum(r["rating"] for r in menu_reviews) / len(menu_reviews)
                    score = compute_score(menu_reviews)
                    ranking.append((score, restaurant, menu, avg_rating, len(menu_reviews)))
            ranking.sort(reverse=True)
            for score, restaurant, menu, avg, count in ranking[:5]:
                st.write(
                    f"- {menu} @ {restaurant}: 평균 {avg:.1f}, 리뷰 {count}개, 점수 {score:.1f}"
                )

    st.subheader("카테고리별 추천 메뉴")
    cuisine_recommendations = []
    for cuisine in cuisines:
        if selected_cuisine != "전체" and cuisine != selected_cuisine:
            continue
        best = recommend_from_reviews(st.session_state.reviews, cuisine)
        if best:
            cuisine_recommendations.append(best)
    if cuisine_recommendations:
        for rec in cuisine_recommendations:
            st.write(
                f"- {rec['cuisine']}: {rec['menu']} @ {rec['restaurant']} (평균 {rec['avg_rating']:.1f}, 리뷰 {rec['count']}개)"
            )
    else:
        st.info("선택된 필터에 맞는 리뷰 기반 추천이 없습니다.")
