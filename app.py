
"""Project 3 MVP: chat interface over RAG + agent (Weeks 10 and 11)."""

import csv
import os
import re
import time
from datetime import datetime

import streamlit as st

from product import answer, execute_action


# ==================================================
# PAGE CONFIGURATION
# ==================================================

LOG = 'feedback_log.csv'

st.set_page_config(
    page_title='Electricity Theft Detection Assistant',
    page_icon='⚡',
    layout='centered'
)


# ==================================================
# CUSTOM STYLING
# ==================================================

st.markdown("""
<style>

/* Background */
[data-testid="stAppViewContainer"] {
    background: linear-gradient(
        135deg,
        #f2f7ff,
        #ffffff,
        #edf5ff
    );
}

[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1000px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Main title */
h1 {
    color: #15528b !important;
    font-weight: 750 !important;
}

/* Subheadings */
h2, h3 {
    color: #164d83 !important;
}

/* Feature cards */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: white;
    border-radius: 15px;
    border-color: #dce8f6;
    box-shadow: 0 3px 12px rgba(25, 75, 130, 0.06);
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background: white;
    border: 1px solid #e2ebf7;
    border-radius: 15px;
    padding: 14px;
    box-shadow: 0 3px 10px rgba(30, 70, 120, 0.04);
    margin-bottom: 12px;
}

/* Chat input */
[data-testid="stChatInput"] {
    border-radius: 15px;
}

/* Buttons */
.stButton > button {
    border-radius: 10px;
    font-weight: 600;
}

.stButton > button[kind="primary"] {
    background: #176bb2;
    color: white;
    border: none;
}

/* Footer */
.footer {
    text-align: center;
    color: #8495aa;
    font-size: 12px;
    padding: 25px 0 5px 0;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# APPLICATION HEADER
# ==================================================

col1, col2 = st.columns([1, 8])

with col1:
    st.markdown(
        "<div style='font-size:55px; text-align:center;'>⚡</div>",
        unsafe_allow_html=True
    )

with col2:
    st.title("Electricity Theft Detection Assistant")

    st.caption(
        "Intelligent electricity monitoring and anomaly detection."
    )

st.info(
    "⚡ AI-powered monitoring | RAG | Intelligent Agent | Human Approval"
)


# ==================================================
# FEATURE CARDS
# ==================================================

st.subheader("Explore Assistant Features")

c1, c2, c3 = st.columns(3)

with c1:
    with st.container(border=True):
        st.markdown("## 🔎")
        st.markdown("**Smart Record Search**")
        st.caption(
            "Retrieve relevant information using "
            "Retrieval-Augmented Generation (RAG)."
        )

with c2:
    with st.container(border=True):
        st.markdown("## 🤖")
        st.markdown("**AI Assistant**")
        st.caption(
            "Get answers and assistance through "
            "an intelligent agent."
        )

with c3:
    with st.container(border=True):
        st.markdown("## 🛡️")
        st.markdown("**Human Approval**")
        st.caption(
            "Review and confirm proposed actions "
            "before execution."
        )


# ==================================================
# SESSION STATE
# ==================================================

if 'messages' not in st.session_state:
    st.session_state.messages = []
    st.session_state.pending = None


# ==================================================
# PRIVACY MASKING
# ==================================================

MASKS = [
    (r'\b\d{5}-\d{7}-\d\b', '[CNIC]'),

    (r'(?:\+92[- ]?|\b0)3\d{2}[- ]?\d{7}\b', '[PHONE]'),

    (r'\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b', '[EMAIL]')
]


def mask(text):
    for pat, tag in MASKS:
        text = re.sub(pat, tag, text)

    return text


# ==================================================
# FEEDBACK AND ACTIVITY LOGGING
# ==================================================

def log_event(kind, question='', reply='', extra=''):

    new = not os.path.exists(LOG)

    with open(LOG, 'a', newline='', encoding='utf-8') as f:

        w = csv.writer(f)

        if new:
            w.writerow([
                'time',
                'kind',
                'question',
                'reply',
                'extra'
            ])

        w.writerow([
            datetime.now().isoformat(timespec='seconds'),
            kind,
            mask(question),
            mask(reply[:300]),
            extra
        ])


# ==================================================
# CHAT SECTION
# ==================================================

st.divider()

st.subheader("💬 Assistant Chat")

st.caption(
    "Ask about meters, unusual usage, inspections, "
    "and electricity records."
)


# ==================================================
# DISPLAY CONVERSATION HISTORY
# ==================================================

for i, m in enumerate(st.session_state.messages):

    with st.chat_message(m['role']):

        st.write(m['content'])

        if m.get('sources'):

            st.caption(
                'Sources: ' + '; '.join(m['sources'])
            )

        waiting = (
            st.session_state.pending
            and i == len(st.session_state.messages) - 1
        )

        if (
            m['role'] == 'assistant'
            and not m.get('rated')
            and not waiting
        ):

            c1, c2, _ = st.columns([1, 1, 8])

            if c1.button('👍', key=f'up{i}'):

                m['rated'] = 'up'

                log_event(
                    'rating',
                    m.get('question', ''),
                    m['content'],
                    'up'
                )

            if c2.button('👎', key=f'down{i}'):

                m['rated'] = 'down'

                log_event(
                    'rating',
                    m.get('question', ''),
                    m['content'],
                    'down'
                )


# ==================================================
# ACTION WAITING FOR USER CONFIRMATION
# ==================================================

if st.session_state.pending:

    act = st.session_state.pending

    st.warning(
        f"Confirm this action: {act['summary']}"
    )

    c1, c2 = st.columns(2)

    if c1.button(
        '✓ Confirm Action',
        type='primary'
    ):

        result = execute_action(act)

        st.session_state.messages.append({
            'role': 'assistant',
            'content': result
        })

        log_event(
            'action',
            '',
            result,
            act['tool']
        )

        st.session_state.pending = None

        st.rerun()

    if c2.button('✕ Cancel'):

        st.session_state.messages.append({
            'role': 'assistant',
            'content': 'Cancelled. Nothing was done.'
        })

        log_event(
            'action_cancelled',
            '',
            '',
            act['tool']
        )

        st.session_state.pending = None

        st.rerun()


# ==================================================
# NEW QUESTION
# ==================================================

question = st.chat_input(
    '⚡ Ask about meters, unusual usage, inspections...'
)

if question:

    st.session_state.messages.append({
        'role': 'user',
        'content': question
    })

    t0 = time.perf_counter()

    try:

        with st.spinner('Checking the records...'):

            out = answer(
                question,
                st.session_state.messages
            )

    except Exception as e:

        out = {
            'answer': (
                'Sorry, the assistant is unavailable right now. '
                'Please try again in a minute.'
            ),
            'sources': [],
            'pending_action': None
        }

        log_event(
            'error',
            question,
            '',
            type(e).__name__
        )

    secs = time.perf_counter() - t0

    st.session_state.messages.append({
        'role': 'assistant',
        'content': out['answer'],
        'sources': out.get('sources', []),
        'question': question
    })

    st.session_state.pending = out.get('pending_action')

    log_event(
        'answer',
        question,
        out['answer'],
        f'{secs:.2f}s'
    )

    st.rerun()


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.markdown("""
<div class="footer">
    ⚡ Electricity Theft Detection Assistant
    <br>
    Intelligent Monitoring • RAG • AI Agent
</div>
""", unsafe_allow_html=True)
