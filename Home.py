import streamlit as st

st.set_page_config(
    page_title="SoccerData Analytics",
    page_icon="⚽",
    layout="wide"
)

st.title("⚽ Welcome to SoccerData Analytics")
st.markdown("---")

st.markdown("""
## Your Ultimate Football Analysis Platform

Welcome to SoccerData, a comprehensive analytics platform for exploring 
the 2022 FIFA World Cup Qatar data.

### 🎯 What You Can Do

**🤼‍♂️ Team Analysis** - Passing networks, shot analysis, and team movement

**🏃‍♂️ Player Comparison** - Compare players across multiple dimensions

**🥅 Expected Goals (xG)** - Shot quality analysis with xG modeling

### 🚀 Get Started

Use the sidebar to navigate to different sections! ⚽
""")

st.sidebar.success("Select a page above to get started.")