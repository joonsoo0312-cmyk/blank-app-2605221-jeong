import streamlit as st
from collections import defaultdict
from datetime import datetime

st.title("📝 메뉴 & 음식점 리뷰 정리")
st.write("메뉴별, 음식점별로 리뷰를 작성하고 분류별로 정리해서 확인할 수 있습니다.")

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

selected_cuisine = st.selectbox("분류 선택", cuisines)
restaurant_name = st.text_input("음식점 이름", "", max_chars=50)

menu_options = st.session_state.menu_items[selected_cuisine] + ["직접 입력"]
selected_menu = st.selectbox("메뉴 선택", menu_options)
custom_menu = st.text_input("직접 입력 메뉴", "") if selected_menu == "직접 입력" else ""
review_rating = st.slider("별점", 1, 5, 4)
review_text = st.text_area("리뷰 내용", "", height=140)

submit_col, reset_col = st.columns([1, 1])
with submit_col:
    if st.button("리뷰 저장"):
        if not restaurant_name.strip():
            st.warning("음식점 이름을 입력해주세요.")
        elif selected_menu == "직접 입력" and not custom_menu.strip():
            st.warning("직접 입력 메뉴를 작성해주세요.")
        else:
            menu_name = custom_menu.strip() if selected_menu == "직접 입력" else selected_menu
            if menu_name not in st.session_state.menu_items[selected_cuisine]:
                st.session_state.menu_items[selected_cuisine].append(menu_name)
            st.session_state.reviews.append({
                "created": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "cuisine": selected_cuisine,
                "restaurant": restaurant_name.strip(),
                "menu": menu_name,
                "rating": review_rating,
                "text": review_text.strip()
            })
            st.success(f"{selected_cuisine} · {restaurant_name.strip()} · {menu_name} 리뷰가 저장되었습니다.")

with reset_col:
    if st.button("모두 초기화"):
        st.session_state.reviews = []
        st.session_state.menu_items = {key: value.copy() for key, value in starting_menus.items()}
        st.info("리뷰와 추가 메뉴가 초기화되었습니다.")

st.write("---")

filter_cuisine = st.selectbox("표시할 분류 필터", ["전체"] + cuisines)
filter_restaurant = st.text_input("음식점 필터 (선택)", "")

filtered_reviews = []
for review in st.session_state.reviews:
    if filter_cuisine != "전체" and review["cuisine"] != filter_cuisine:
        continue
    if filter_restaurant.strip() and filter_restaurant.strip().lower() not in review["restaurant"].lower():
        continue
    filtered_reviews.append(review)

st.subheader(f"등록된 리뷰 ({len(filtered_reviews)}개)")
if not filtered_reviews:
    st.info("아직 리뷰가 없습니다. 위에서 리뷰를 작성해보세요.")
else:
    grouped = defaultdict(lambda: defaultdict(list))
    for review in filtered_reviews:
        grouped[review["cuisine"]][review["restaurant"]].append(review)

    for cuisine, restaurants in grouped.items():
        with st.expander(f"{cuisine} ({sum(len(v) for v in restaurants.values())}개 리뷰)", expanded=True):
            for restaurant, reviews in restaurants.items():
                with st.expander(f"{restaurant} ({len(reviews)}개)"):
                    for review in reviews:
                        review_text = review['text'] or '리뷰가 비어있습니다.'
                        st.markdown(
                            f"**{review['menu']}** — ⭐ {review['rating']} / 5  \n> {review_text}  \n_작성일: {review['created']}_"
                        )

    st.write("---")
    st.subheader("요약")
    summary = defaultdict(lambda: defaultdict(int))
    for review in filtered_reviews:
        summary[review["cuisine"]][review["restaurant"]] += 1

    for cuisine, restaurants in summary.items():
        st.write(f"**{cuisine}**")
        for restaurant, count in restaurants.items():
            st.write(f"- {restaurant}: {count}개 리뷰")
