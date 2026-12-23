# =====================================================================
#  email_approval_app.py: Approve, Edit or Reject what the agent does
#
#  The agent writes an email, then STOPS and waits for you.
#  Nothing is really sent: send_email only returns a text message.
#
#  RUN (inside the extras folder):
#      streamlit run email_approval_app.py
#  You need OPENAI_API_KEY in your .env file.
# =====================================================================

import streamlit as st
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

load_dotenv()


# ---------- 1) The tool that needs permission ----------
def send_email(recipient: str, subject: str, body: str) -> str:
    """Send an email to a person."""
    return f"Email sent to {recipient} with subject '{subject}'"


# ---------- 2) The agent (same as notebook 6) ----------
def make_agent():
    ask_human = HumanInTheLoopMiddleware(
        interrupt_on={"send_email": {"allowed_decisions": ["approve", "edit", "reject"]}},
        interrupt_mode="per_call",
    )
    return create_agent(
        model="openai:gpt-6-luna",
        tools=[send_email],
        system_prompt="You write and send short, polite emails. Use the send_email tool.",
        checkpointer=InMemorySaver(),
        middleware=[ask_human],
    )


# ---------- 3) Remember things between clicks ----------
# Streamlit runs this whole file again after every click.
# Anything we save in st.session_state is not lost.
if "agent" not in st.session_state:
    st.session_state.agent = make_agent()
    st.session_state.result = None      # nothing asked yet


def run_agent(agent_input):
    """Run the agent, save the result, then show the page again."""
    config = {"configurable": {"thread_id": "email-chat"}}
    with st.spinner("Working..."):
        st.session_state.result = st.session_state.agent.invoke(agent_input, config, version="v2")
    st.rerun()


# ---------- 4) The page ----------
st.title("Email Assistant With Approval")
st.caption("The agent writes the email. You decide what happens. No real email is sent.")

result = st.session_state.result

# Screen 1: nothing asked yet
if result is None:
    request = st.text_area("What should I send?", "Tell riya@example.com that today's class starts at 7 PM.")

    if st.button("Write the email"):
        run_agent({"messages": request})

# Screen 2: the agent is paused and waits for our decision
elif result.interrupts:
    waiting = result.interrupts[0]
    email = waiting.value["args"]

    st.warning("The agent wants to send this email. Check it first.")
    recipient = st.text_input("To", email["recipient"])
    subject = st.text_input("Subject", email["subject"])
    body = st.text_area("Message", email["body"])
    reason = st.text_input("Reason (only used if you reject)", "Do not send this email.")

    if st.button("Approve as written"):
        decision = {"type": "approve"}
        run_agent(Command(resume={waiting.id: decision}))

    if st.button("Send my edited version"):
        edited_email = {"recipient": recipient, "subject": subject, "body": body}
        decision = {"type": "edit", "edited_action": {"name": "send_email", "args": edited_email}}
        run_agent(Command(resume={waiting.id: decision}))

    if st.button("Reject"):
        decision = {"type": "reject", "message": reason}
        run_agent(Command(resume={waiting.id: decision}))

# Screen 3: finished
else:
    last_message = result.value["messages"][-1]
    st.success(last_message.text)

    if st.button("Start again"):
        st.session_state.clear()        # forget everything
        st.rerun()
