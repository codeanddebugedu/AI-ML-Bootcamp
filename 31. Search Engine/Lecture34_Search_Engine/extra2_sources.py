# =====================================================================
#  EXTRA 2: show links to the sources under each answer
#
#  Same as step 5. Look for the word NEW.
#
#  RUN:    streamlit run extra2_sources.py
#  NEEDS:  the same keys as step 4
# =====================================================================

import streamlit as st

from step4_agent import agent   # the agent we already made


# ---------- PART 1: Run the agent and show its steps ----------
def run_agent(messages):
    links = []   # NEW

    with st.status("Thinking...") as status:
        result = agent.invoke({"messages": messages})

        for message in result["messages"]:

            # The AI picked a tool
            if message.type == "ai":
                for call in message.tool_calls:
                    tool_name = call["name"]
                    tool_input = call["args"]
                    st.write(f"**{tool_name}**: {tool_input}")

            # The tool sent back its result
            if message.type == "tool":
                st.caption(f"{message.text[:200]}...")

                # NEW: our tools write "Link: ..." or "From: ..." on a line
                for line in message.text.split("\n"):
                    if line.startswith("Link: ") or line.startswith("From: "):
                        links.append(line[6:])   # skip the first 6 letters

        status.update(label="Done. Click to see the steps.", state="complete")

    last_message = result["messages"][-1]
    return last_message.text, links   # NEW: we return two things


# ---------- PART 2: The page and the chat memory ----------
st.title("Search Assistant")
st.write("I can search Wikipedia, research papers, the web and our college handbook.")

if "messages" not in st.session_state:
    st.session_state.messages = []

# A shorter name for the same list
messages = st.session_state.messages

# Show the old messages
for message in messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# ---------- PART 3: A new question ----------
question = st.chat_input("Ask me anything")

if question:
    # Save and show the question
    messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)

    # Get and show the answer
    with st.chat_message("assistant"):
        try:
            # Only the last 6 messages, to stay inside the free Groq limit
            answer, links = run_agent(messages[-6:])

            # NEW: add the links under the answer
            if len(links) > 0:
                answer = answer + "\n\n**Sources**\n"
                for link in links:
                    answer = answer + f"- {link}\n"

        except Exception as error:
            print(f"Error: {error}")   # the real error, in the terminal
            answer = "Something went wrong. Please wait a minute and ask again."

        st.write(answer)

    # Save the answer
    messages.append({"role": "assistant", "content": answer})
