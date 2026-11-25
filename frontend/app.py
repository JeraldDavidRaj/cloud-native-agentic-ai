import streamlit as st
import httpx


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Cloud-Native AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_URL = "http://127.0.0.1:8000/chat"
HEALTH_URL = "http://127.0.0.1:8000/health"


# ==========================================
# SESSION STATE
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "queued_prompt" not in st.session_state:
    st.session_state.queued_prompt = None


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

/* Overall application */
.stApp {
    background: #ffffff;
    color: #202123;
}

/* Main page uses the available screen width */
[data-testid="stMainBlockContainer"] {
    width: 100% !important;
    max-width: 1200px !important;
    padding: 2rem 3rem 7rem 3rem !important;
    margin: 0 auto !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    width: 290px !important;
    min-width: 290px !important;
    background: #f7f7f8;
    border-right: 1px solid #e5e7eb;
}

/* Normal readable typography */
.stApp, .stApp p, .stApp label {
    font-size: 16px;
}

h1 {
    font-size: 30px !important;
    font-weight: 700 !important;
    letter-spacing: -0.7px;
}

h2 {
    font-size: 23px !important;
}

h3 {
    font-size: 19px !important;
}

/* Sidebar headings */
section[data-testid="stSidebar"] h2 {
    font-size: 21px !important;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background: #f7f7f8;
    border-radius: 16px;
    padding: 18px 22px;
    margin-bottom: 18px;
    border: 1px solid #eeeeef;
}

/* Chat input */
[data-testid="stChatInput"] {
    max-width: 950px;
    margin-left: auto;
    margin-right: auto;
}

[data-testid="stChatInput"] textarea {
    font-size: 16px !important;
}

/* Buttons */
.stButton button {
    border-radius: 10px;
    min-height: 42px;
    font-size: 15px;
}

/* Suggested prompt cards */
div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 14px;
}

/* Dividers */
hr {
    border-color: #e5e7eb;
}

/* Hide default Streamlit footer and menu */
footer {
    visibility: hidden;
}

#MainMenu {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("## 🤖 Cloud-Native AI")

    st.caption("Your intelligent AI workspace")

    st.divider()

    if st.button(
        "＋  New conversation",
        use_container_width=True,
        type="primary"
    ):
        st.session_state.messages = []
        st.session_state.queued_prompt = None
        st.rerun()

    st.divider()

    st.markdown("### System status")

    try:
        health = httpx.get(HEALTH_URL, timeout=3.0)

        if health.status_code == 200:
            st.success("Backend online")
        else:
            st.error("Backend unavailable")

    except httpx.HTTPError:
        st.error("Backend offline")

    st.divider()

    st.markdown("### Security centre")

    st.markdown("🛡️ Prompt injection detection")
    st.markdown("🔒 Personal information masking")
    st.markdown("⚙️ Tool argument validation")
    st.markdown("🚦 Request rate limiting")
    st.markdown("🔍 Output validation")
    st.markdown("📋 Audit logging")

    st.divider()

    st.markdown("### Conversation")

    st.caption(
        f"{len(st.session_state.messages)} messages"
    )

    if st.button("Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()

    st.caption("Powered by Google Gemini")
    st.caption("FastAPI · Python · Streamlit")


# ==========================================
# MAIN HEADER
# ==========================================

st.markdown("# Cloud-Native Agentic AI")

st.markdown(
    "An intelligent assistant with secure tool execution, "
    "input protection and auditable interactions."
)

st.divider()


# ==========================================
# WELCOME SCREEN
# ==========================================

if not st.session_state.messages:

    st.write("")

    st.markdown(
        "<h2 style='text-align:center; margin-top:65px;'>"
        "How can I help you today?</h2>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center; color:#777;'>"
        "Ask a question or choose a suggested task below."
        "</p>",
        unsafe_allow_html=True
    )

    st.write("")

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "🧮  Calculate something\n\nTry 250 × 40",
            use_container_width=True
        ):
            st.session_state.queued_prompt = "Calculate 250 * 40"
            st.rerun()

        if st.button(
            "👤  Find a customer\n\nLook up customer 101",
            use_container_width=True
        ):
            st.session_state.queued_prompt = "Look up customer 101"
            st.rerun()

    with col2:

        if st.button(
            "🌐  Retrieve public data\n\nFetch public post 1",
            use_container_width=True
        ):
            st.session_state.queued_prompt = "Fetch public post 1"
            st.rerun()

        if st.button(
            "💡  Ask a question\n\nExplain artificial intelligence",
            use_container_width=True
        ):
            st.session_state.queued_prompt = "Explain artificial intelligence"
            st.rerun()


# ==========================================
# DISPLAY CHAT HISTORY
# ==========================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# ==========================================
# CHAT INPUT
# ==========================================

user_prompt = st.chat_input(
    "Message Cloud-Native AI..."
)

if st.session_state.queued_prompt:

    user_prompt = st.session_state.queued_prompt
    st.session_state.queued_prompt = None


# ==========================================
# PROCESS USER MESSAGE
# ==========================================

if user_prompt:

    st.session_state.messages.append({
        "role": "user",
        "content": user_prompt
    })

    with st.chat_message("user"):
        st.markdown(user_prompt)

    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            try:

                response = httpx.post(
                    API_URL,
                    json={"message": user_prompt},
                    timeout=120.0
                )

                response.raise_for_status()

                result = response.json()

                assistant_response = result["response"]

                st.markdown(assistant_response)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": assistant_response
                })

            except httpx.ConnectError:

                assistant_response = (
                    "I cannot connect to the backend. "
                    "Please check whether FastAPI is running."
                )

                st.error(assistant_response)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": assistant_response
                })

            except httpx.HTTPError:

                assistant_response = (
                    "The API request failed. Please try again."
                )

                st.error(assistant_response)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": assistant_response
                })

            except (KeyError, ValueError):

                assistant_response = (
                    "The backend returned an unexpected response."
                )

                st.error(assistant_response)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": assistant_response
                })
                
