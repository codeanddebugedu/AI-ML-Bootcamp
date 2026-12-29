# =====================================================================
#  STEP 2: add settings in a sidebar (still no AI)
#
#  RUN:  streamlit run step2_sidebar.py
# =====================================================================

import streamlit as st

# ---------- PART 1: The sidebar ----------
# st.sidebar puts things on the left side of the page

st.sidebar.title("Settings")

# type="password" shows dots, so nobody can read your key
api_key = st.sidebar.text_input("Your OpenAI API key:", type="password")

# A dropdown list. The first model is already selected
model_name = st.sidebar.selectbox("Model:", ["gpt-6-luna", "gpt-6.1-terra", "gpt-6-sol"])

# Sliders. The 3 numbers are: smallest, biggest, starting value
# Temperature = how creative the answer is (0 = same style, 1 = more creative)
temperature = st.sidebar.slider("Temperature:", 0.0, 1.0, 0.7)

# Max tokens = how long the answer can be (1 token is a small piece of a word)
max_tokens = st.sidebar.slider("Max tokens:", 50, 1000, 300)

# ---------- PART 2: The main page ----------
# Show what the user selected in the sidebar

st.title("Doubt Solver")

st.write(f"Model: {model_name}")
st.write(f"Temperature: {temperature}")
st.write(f"Max tokens: {max_tokens}")

# "" means empty text, so the user has not typed a key yet
if api_key == "":
    st.write("Key: missing")
else:
    st.write("Key: entered")
