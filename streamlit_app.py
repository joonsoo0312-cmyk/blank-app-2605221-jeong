import streamlit as st
import random

st.title("🍽️ 점심 메뉴 정하기")
st.write("아래에서 한식을 포함한 메뉴 종류를 선택하고 `추천 메뉴` 버튼을 눌러 점심을 정하세요.")

cuisine = st.radio("분류를 선택하세요:", ("한식", "중식", "일식", "양식"))

menus = {
    "한식": ["비빔밥", "된장찌개", "불고기", "김치찌개", "제육볶음", "갈비탕", "냉면"],
    "중식": ["짜장면", "짬뽕", "탕수육", "마파두부", "볶음밥"],
    "일식": ["초밥", "라멘", "우동", "가츠동", "회덮밥"],
    "양식": ["스테이크", "파스타", "피자", "샐러드", "리조또"]
}

st.write(f"**선택된 분류:** {cuisine}")

if st.button("추천 메뉴"):
    choice = random.choice(menus[cuisine])
    st.success(f"오늘의 점심 추천: {choice}")

st.write("---")
st.write("원한다면 메뉴 목록을 확인하거나 직접 입력해서 추가할 수 있습니다.")

with st.expander("메뉴 목록 보기"):
    for k, v in menus.items():
        st.write(f"**{k}**: {', '.join(v)}")

custom = st.text_input("직접 메뉴 추가 (선택):", "")
if st.button("추가하기"):
    if custom.strip() == "":
        st.warning("추가할 메뉴를 입력하세요.")
    else:
        menus[cuisine].append(custom.strip())
        st.success(f"{cuisine} 분류에 '{custom.strip()}' 가 추가되었습니다.")
