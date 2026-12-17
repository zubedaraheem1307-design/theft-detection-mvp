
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
# CUSTOM CSS
# ==================================================

st.markdown("""
<style>

/* Background */

[data-testid="stAppViewContainer"] {
    background: linear-gradient(
        135deg,
        #f4f8ff 0%,
        #ffffff 55%,
        #edf5ff 100%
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


/* Main header */

.hero {
    background: linear-gradient(
        120deg,
        #073763,
        #1265ae,
        #2788d8
    );
    padding: 32px 30px;
    border-radius: 20px;
    box-shadow: 0 8px 25px rgba(15, 78, 140, 0.18);
    margin-bottom: 25px;
    color: white;
}

.hero-content {
    display: flex;
    align-items: center;
    gap: 20px;
}

.logo {
    min-width: 68px;
    height: 68px;
    background: rgba(255,255,255,0.17);
    border: 1px solid rgba(255,255,255,0.3);
    border-radius: 18px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 43px;
}

.hero h1 {
    color: white !important;
    font-size: 29px !important;
    font-weight: 750 !important;
    margin: 0 !important;
    line-height: 1.3;
}

.hero p {
    color: #e3f1ff !important;
    font-size: 14px;
    margin-top: 8px;
    margin-bottom: 0;
}

.hero-tag {
    display: inline-block;
    background: rgba(255,255,255,0.16);
    border: 1px solid rgba(255,255,255,0.25);
    border-radius: 20px;
    padding: 5px 12px;
    font-size: 11px;
    color: white;
    margin-top: 13px;
}


/* Feature cards */

.feature-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 13px;
    margin-bottom: 28px;
}

.feature-card {
    background: white;
    border: 1px solid #e2ebf7;
    border-radius: 14px;
    padding: 17px;
    box-shadow: 0 3px 12px rgba(25, 75, 130, 0.06);
    transition: transform 0.2s, box-shadow 0.2s;
}

.feature-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 7px 18px rgba(25, 75, 130, 0.12);
}

.feature-icon {
    font-size: 25px;
    margin-bottom: 8px;
}

.feature-title {
    color: #164d83;
    font-size: 14px;
    font-weight: 700;
    margin-bottom: 5px;
}

.feature-description {
    color: #718096;
    font-size: 11px;
    line-height: 1.5;
}


/* Chat heading */

.section-heading {
    color: #164d83;
    font-size: 19px;
    font-weight: 700;
    margin-top: 10px;
    margin-bottom: 5px;
}

.section-subtitle {
    color: #8291a5;
    font-size: 12px;
    margin-bottom: 14px;
}


/* Chat messages */

[data-testid="stChatMessage"] {
    background: white;
    border: 1px solid #e6edf6;
    border-radius: 15px;
    padding: 14px;
    box-shadow: 0 3px 10px rgba(30, 70, 120, 0.04);
    margin-bottom: 12px;
}


/* Chat input */

[data-testid="stChatInput"] {
    border-radius: 16px;
}

[data-testid="stChatInput"] textarea {
    background: white;
    border-radius: 14px;
}


/* Buttons */

.stButton > button {
    border-radius: 10px;
    font-weight: 600;
    transition: all 0.2s;
}

.stButton > button[kind="primary"] {
    background: linear-gradient(
        120deg,
        #1265ae,
        #2788d8
    );
    border: none;
    color: white;
}


/* Alerts */

[data-testid="stAlert"] {
    border-radius: 13px;
}


/* Footer */

.footer {
    text-align: center;
    color: #9aa9ba;
    font-size: 11px;
    padding: 25px 0 5px 0;
}


/* Mobile responsive */

@media (max-width: 650px) {

    .hero {
        padding: 22px 17px;
    }

    .hero h1 {
        font-size: 21px !important;
    }

    .logo {
        min-width: 52px;
        height: 52px;
        font-size: 32px;
    }

    .feature-grid {
        grid-template-columns: 1fr;
    }
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# APPLICATION HEADER
# ==================================================

st.markdown("""
<div class="hero">
    <div class="hero-content">

        <div class="logo">⚡</div>

        <div>
            <h1>Electricity Theft Detection Assistant</h1>

            <p>
                Intelligent electricity monitoring and anomaly detection.
                <br>
                Ask questions, explore records, and review unusual consumption.
            </p>

            <span class="hero-tag">
                ✦ AI-Powered Monitoring Assistant
            </span>
        </div>

    </div>
</div>
""", unsafe_allow_html=True)


# ==================================================
# FEATURE CARDS
# ==================================================

st.markdown("""
<div class="feature-grid">

    <div class="feature-card">
        <div class="feature-icon">🔎</div>

        <div class="feature-title">
            Smart Record Search
        </div>

        <div class="feature-description">
            Retrieve relevant information using
            Retrieval-Augmented Generation (RAG).
        </div>
    </div>


    <div class="feature-card">
        <div class="feature-icon">🤖</div>

        <div class="feature-title">
            AI Assistant
        </div>

        <div class="feature-description">
            Get answers and assistance through
            an intelligent agent.
        </div>
    </div>


    <div class="feature-card">
        <div class="feature-icon">🛡️</div>

        <div class="feature-title">
            Human Approval
        </div>

        <div class="feature-description">
            Review and confirm proposed actions
            before execution.
        </div>
    </div>

</div>
""", unsafe_allow_html=True)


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
# CHAT SECTION HEADING
# ==================================================

st.markdown("""
<div class="section-heading">
    💬 Assistant Chat
</div>

<div class="section-subtitle">
    Ask about meters, unusual usage, inspections, and electricity records.
</div>
""", unsafe_allow_html=True)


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
        f"⚠️ Confirm this action: {act['summary']}"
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

        with st.spinner('🔎 Checking the records...'):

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

st.markdown("""
<div class="footer">

    ⚡ Electricity Theft Detection Assistant

    <br>

    Intelligent Monitoring • RAG • AI Agent

</div>
""", unsafe_allow_html=True)
