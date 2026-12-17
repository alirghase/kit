# Log

Five lines per session: built, broke, looked up, predicted, actual.

> **Written by Claude, not by me.** The entries for 13–16 Dec were written by Claude from my daily session records, at my request on 17 Dec. They are a summary of the record, not my own recall from memory. Timed cold rebuilds are logged separately and only ever by me.

## 16 Dec 2026: `llm.py` retries, tests 2 to 5
- **Built:** Swapped the fake sender's `count` for a `requests_history` list and checked it with `requests_history == ['hi']` (one line checks the count and the content); made each test clear its lists first (test isolation); a scripted fake sender (`scripted_responses`, a list of `[status, text]` pairs read by `len(requests_history) - 1`); a retry loop with a 0.5 s wait and `MAX_TRIES = 3`; my own error types `LLMError`, `PermanentError` and `RetryLimitError`; no retry for any 4xx except 429 (`400 <= status <= 499`). Five tests, all green, pushed (`2b616d0` to `39c803b`).
- **Broke:** An unneeded `global` (ruff `PLW0602`); `'hi' == ['hi']` (text vs list); `= []` inside a test made a new local list; `while` checked `response[1]` (the text) and threw away the retry's answer, so the script ran out (`IndexError`); the loop sent 4 times because the first send wasn't counted; checked `tries >= MAX_TRIES` after the loop instead of the response, so it `DID NOT RAISE`; a `raise` at the top level of `llm.py` stopped every test from loading; `!= 400` instead of `== 400`; `400 >= status <= 499`; `assert x = y` three times; `RunTimeError`; git `--ammend` and an apostrophe inside single quotes.
- **Looked up:** HTTP status codes and which to retry (Anthropic's errors page: retry 429, 500, 504 and 529; never 400, 401, 403, 404 or 413); Anthropic's SDK retry defaults (first wait 0.5 s, doubling, cap 8 s, 2 retries); `pytest.raises`; `raise` and custom exception classes with inheritance; `.append()` vs `.extend()`; chained comparisons and `range()`; `uv run pytest -s` to see prints.
- **Predicted:** Loop version 3: "both pass, two iterations, reply 200". Test 4 (400): "will fail… it will go to raise runtime error". Most other runs had no prediction.
- **Actual:** Loop: test 1 failed `assert 200 == 'Hello'` (I returned the status, not the text) and test 2 hit `IndexError`. Test 4: `IndexError`, not `RuntimeError`, because the loop retried the 400 before reaching the `raise`. Q4 (`Retry-After` over my limit) cold re-ask: Redo, third session running.

## 15 Dec 2026: `llm.py`, the first green test
- **Built:** `llm.py` with the first `call_with_retries(request, sender, waiter)`: call the sender, return `response[1]`. Added the import to the test. First green test (`1 passed`). Committed `c0655a2`.
- **Broke:** `NameError: call_with_retries` even after `llm.py` existed, because the test file never imported it.
- **Looked up:** What `pyproject.toml` is (the line that matters: `pythonpath = ["."]`); `make check` vs pytest (`make check` runs ruff, then pytest); request vs response; server vs API vs endpoint vs POST.
- **Predicted:** After creating `llm.py`: "I think the test will pass."
- **Actual:** It failed with the same `NameError` until I added `from llm import call_with_retries`. Each file only knows the names defined in it or imported into it.

## 14 Dec 2026: the fakes and the first test
- **Built:** `tests/test_llm.py` with `fake_sender` (returns `[200, 'Hello']`, counts calls), `fake_waiter` (records wait times in a list), and `test_success_first_time` (setup, call, three checks). Three small commits (`a942056`, `24d8f41`, `3a8bbb1`), the last one failing on purpose.
- **Broke:** `def fake_sender(string request)` (Java's order); `'200'` instead of `200` (no error, just a silent `False`); `count += 1` without `global` gave `UnboundLocalError`; `git commit -m` with nothing staged.
- **Looked up:** uv vs pip, and why uv here (uv docs); where `[tool.pytest.ini_options]` lives; how pytest finds tests (`testpaths`, `test_*.py`, `test_` functions); `git commit -am`; what "calling an API" means, precisely.
- **Predicted:** `fake_sender` called three times: "count will be 3". `fake_waiter` with 2, 4, 8: "it will hold [2, 4, 8]". The first test before `llm.py` existed: "it will fail as call_with_retries does not exist yet."
- **Actual:** All three matched. Cold re-asks: Q1 Shaky, Q3 Shaky (thought the maximum wait stops the code; only the retry limit does), Q4 Redo (would wait the full `Retry-After` even when it's over my limit).

## 13 Dec 2026: retries, the ideas before the code
- **Built:** No code yet. Set up uv, pytest and ruff (`b961493`). Worked through the retry questions: when to retry, idempotency, backoff and jitter, `Retry-After`, the behaviour table, testing with fakes.
- **Broke:** My first answer to "should it retry?" was "send the message again" for everything. Mixed up rate limit (the server's cap) with retry limit (mine). Wrote behaviours as reasons instead of what the code does, so a test couldn't check them.
- **Looked up:** Idempotency and idempotency keys; thundering herd and jitter; exponential backoff and a maximum wait; dependency injection (the torch with a battery slot; `greet` with a fake clock).
- **Predicted:** Behaviour table, row 5 (429 with `Retry-After: 20`, then 200): "3 requests in total", then "3 tries". Row 6 (`Retry-After: 3600`): "6 requests", then "1 request".
- **Actual:** Row 5 is 2 requests: wrong twice. Row 6 is 1 request and an error that includes the wait time: right on the second try. Q1, Q3, Q4, the behaviour table, testing with fakes and the first test all marked Shaky.
