
"""Project 3 MVP: chat interface over RAG + agent (Weeks 10 and 11)."""

import csv
import os
import re
import time
from datetime import datetime

import streamlit as st

from product import answer, execute_action


# ---- Page configuration ----
LOG = 'feedback_log.csv'

st.set_page_config(
    page_title='Electricity Theft Detection Assistant',
    page_icon='⚡',
    layout='centered'
)


# ---- Custom styling ----
st.markdown("""
<style>
.main-title {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 5px;
}

.bolt {
    font-size: 48px;
    color: #FFD700;
    line-height: 1;
}

.title-text {
    font-size: 30px;
    font-weight: 700;
    color: #1976D2;
    line-height: 1.2;
}

.subtitle {
    color: #808080;
    font-size: 15px;
    margin-top: 10px;
    margin-bottom: 20px;
}

</style>
""", unsafe_allow_html=True)


# ---- Application header ----
st.markdown("""
<div class="main-title">
    <span class="bolt">⚡</span>
    <span class="title-text">
        Electricity Theft Detection Assistant
    </span>
</div>

<div class="subtitle">
    Intelligent electricity monitoring and anomaly detection.
    <br>
    Flags unusual consumption for review. Actions need your OK.
</div>
""", unsafe_allow_html=True)


# ---- Session state ----
if 'messages' not in st.session_state:
    st.session_state.messages = []
    st.session_state.pending = None


# ---- Privacy masking ----
MASKS = [
    (r'\b\d{5}-\d{7}-\d\b', '[CNIC]'),
    (r'(?:\+92[- ]?|\b0)3\d{2}[- ]?\d{7}\b', '[PHONE]'),
    (r'\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b', '[EMAIL]')
]


def mask(text):
    for pat, tag in MASKS:
        text = re.sub(pat, tag, text)
    return text


# ---- Feedback and activity logging ----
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


# ---- Display conversation history ----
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


# ---- Action waiting for user confirmation ----
if st.session_state.pending:

    act = st.session_state.pending

    st.warning(
        f"Confirm this action: {act['summary']}"
    )

    c1, c2 = st.columns(2)

    if c1.button('Confirm', type='primary'):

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

    if c2.button('Cancel'):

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


# ---- New question ----
question = st.chat_input(
    'Ask about meters, unusual usage, inspections...'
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
