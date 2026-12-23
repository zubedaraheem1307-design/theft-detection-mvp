"""Fast tests: run on every push."""
import json
import os

import numpy as np
import pytest

from product import answer, execute_action
from monitoring.drift import psi
from monitoring.logs import log_event


def test_psi_is_zero_for_identical_samples():
    x = np.random.default_rng(0).normal(size=2000)
    assert psi(x, x) < 1e-6


def test_psi_detects_a_shift():
    rng = np.random.default_rng(0)
    ref = rng.normal(0, 1, 3000)
    cur = rng.normal(1.5, 1, 800)
    assert psi(ref, cur) > 0.25


def test_logs_are_json_and_have_no_question_text():
    rec = log_event('answer', question_len=42, latency_ms=812)
    assert json.loads(json.dumps(rec))['event'] == 'answer'
    assert 'question' not in rec


def test_unknown_action_is_not_executed():
    out = execute_action({'tool': 'delete_everything', 'args': {}, 'summary': 'x'})
    assert out.startswith('Not done')


@pytest.mark.skipif(not os.getenv('LLM_API_KEY'), reason='needs LLM key')
def test_inspection_is_proposed_not_executed():
    out = answer('Schedule an inspection for meter M-102 on 2026-12-20 '
                 'because readings dropped 70 percent', [])
    assert set(out) >= {'answer', 'sources', 'pending_action'}
    assert out['pending_action'] is not None      # proposed, not done
    assert 'summary' in out['pending_action']