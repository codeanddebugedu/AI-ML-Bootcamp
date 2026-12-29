# =====================================================================
#  STEP 1: your first web page (no AI yet)
#
#  RUN:   streamlit run step1_hello_streamlit.py
#  STOP:  press Ctrl + C in the terminal
# =====================================================================

import streamlit as st

# Show a big heading
st.title("Doubt Solver")

# Show normal text
st.write("Ask me any question.")

# Show a box to type in. Whatever the user types is saved in "question"
question = st.text_input("Your question:")

# Show a button. The code inside "if" runs only when the button is clicked
if st.button("Ask"):
    st.write(f"You asked: {question}")

# GOOD TO KNOW: every time you type or click something, Streamlit runs
# this whole file again, from top to bottom.
