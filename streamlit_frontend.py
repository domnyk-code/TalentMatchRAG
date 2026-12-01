import streamlit as st
from time import sleep

from chat_agent.talent_agent import get_response

# Page config

st.set_page_config(
    page_title="TalentMatchAI",
    page_icon="💬",
    layout="centered",
)


# Simple mock backend function

def get_bot_response(user_message: str) -> str:

    with st.spinner('Thinking...'):
        response = get_response(user_message, st.session_state.current_chat)

    return response

# Session state for multiple conversations
if "conversations" not in st.session_state:
    st.session_state.conversations = {
        "Chat 1": []
    }

if "current_chat" not in st.session_state:
    st.session_state.current_chat = "Chat 1"


# Header
st.title("💬 TalentMatch Chatbot")
st.caption("Ask questions about programmers, teams, and projects")



# Chat window
for message in st.session_state.conversations[st.session_state.current_chat]:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Chat input
user_input = st.chat_input("Ask something about our developers or projects…")

if user_input:
    # Store & display user message
    st.session_state.conversations[st.session_state.current_chat].append(
        {"role": "user", "content": user_input}
    )

    if st.session_state.current_chat.startswith("Chat") and len(st.session_state.conversations[st.session_state.current_chat]) == 1:
        new_name = user_input[:30].strip()
        st.session_state.conversations[new_name] = st.session_state.conversations.pop(
            st.session_state.current_chat
        )
        st.session_state.current_chat = new_name

    with st.chat_message("user"):
        st.markdown(user_input)

    # Generate bot response
    full_response = get_bot_response(user_input)

    # Display assistant message with typing effect
    with st.chat_message("assistant"):
        placeholder = st.empty()
        typed_text = ''

        for word in full_response.split(' '):
            typed_text += word + ' '
            placeholder.markdown(typed_text)
            sleep(0.02)

    # Store full assistant message
    st.session_state.conversations[st.session_state.current_chat].append(
        {"role": "assistant", "content": full_response}
    )

# Sidebar
with st.sidebar:
    st.header("💬 Conversations")

    # Create new chat
    if st.button("➕ New chat"):
        chat_name = f"Chat {len(st.session_state.conversations) + 1}"
        st.session_state.conversations[chat_name] = []
        st.session_state.current_chat = chat_name
        st.rerun()

    st.divider()

    # List existing chats
    for chat_name in st.session_state.conversations.keys():
        if st.button(chat_name, key=chat_name):
            st.session_state.current_chat = chat_name
            st.rerun()

    st.divider()
    st.header("ℹ️ About")
    st.write(
        "Internal chatbot prototype for IT companies. "
    )
