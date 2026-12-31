"""Sources wait when a site asks for it and stop when it refuses."""
from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from email.utils import format_datetime

import pytest
import requests

from vagaxcore.sources import catho, gupy, meuhome, retry, solides, trampos


def _response(status: int, body: bytes = b"{}", **headers: str) -> requests.Response:
    response = requests.Response()
    response.status_code = status
    response._content = body
    response.headers.update({key.replace("_", "-"): value for key, value in headers.items()})
    return response


@pytest.fixture
def waits(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    made: list[float] = []
    monkeypatch.setattr(retry.time, "sleep", made.append)
    return made


def _call(*answers: requests.Response | Exception) -> tuple[object, int]:
    """What ``retry_call`` ends with, and how many requests it made."""
    queue, made = list(answers), 0

    def action() -> requests.Response:
        nonlocal made
        made += 1
        answer = queue.pop(0)
        if isinstance(answer, Exception):
            raise answer
        answer.raise_for_status()
        return answer

    try:
        return retry.retry_call(action, "Teste"), made
    except Exception as exc:
        return exc, made


def test_the_wait_the_site_asks_for_is_respected(waits: list[float]) -> None:
    result, made = _call(_response(429, Retry_After="20"), _response(200))
    assert (result.status_code, made) == (200, 2)
    assert waits == [20]


def test_the_wait_can_be_a_date(waits: list[float]) -> None:
    moment = format_datetime(datetime.now(UTC) + timedelta(seconds=30), usegmt=True)
    _, made = _call(_response(503, Retry_After=moment), _response(200))
    assert made == 2
    assert 25 <= waits[0] <= 30


def test_a_block_without_a_wait_gets_a_long_pause(waits: list[float]) -> None:
    result, made = _call(_response(429), _response(429), _response(429))
    assert isinstance(result, retry.Blocked)
    assert made == 3
    assert min(waits) >= 30


@pytest.mark.parametrize("answer", [_response(403), _response(401), _response(429, Retry_After="3600")])
def test_a_refusal_is_not_repeated(answer: requests.Response, waits: list[float]) -> None:
    result, made = _call(answer)
    assert isinstance(result, retry.Blocked)
    assert (made, waits) == (1, [])


def test_a_missing_page_is_not_repeated_nor_a_block(waits: list[float]) -> None:
    result, made = _call(_response(404))
    assert isinstance(result, requests.HTTPError)
    assert (made, waits) == (1, [])


def test_passing_failures_are_repeated_at_varied_times(waits: list[float]) -> None:
    result, made = _call(requests.ConnectionError(), _response(502), _response(200))
    assert (result.status_code, made) == (200, 3)
    assert 1 <= waits[0] <= 2 <= waits[1] <= 3


CONFIG = {"search": {"queries": ["backend", "frontend", "devops"]}, "sources": {"gupy": {"type_sweeps": ["internship"]}}}


@pytest.mark.parametrize("source", [catho, gupy, meuhome, solides, trampos])
def test_a_blocked_source_makes_no_other_request(source, waits: list[float], monkeypatch: pytest.MonkeyPatch) -> None:
    made: list[str] = []

    def refuse(url: str, **_: object) -> requests.Response:
        made.append(url)
        return _response(403)

    monkeypatch.setattr(source, "queries_for_source", lambda *_: ["backend", "frontend"], raising=False)
    config = {**CONFIG, "sources": {**CONFIG["sources"], "meuhome": {"areas": ["Tecnologia", "Dados"]}}}
    if source is catho:
        monkeypatch.setattr(catho, "_passes", lambda *_: catho.WORK_MODEL_PASSES)
    if source is solides:
        class Refusing:
            def call(self, *_: object) -> dict:
                refuse("solides").raise_for_status()
                return {}

        assert solides.fetch(config, client=Refusing()) == []
    elif source is gupy:
        assert gupy.fetch(config, get=refuse) == []
    else:
        monkeypatch.setattr(source.requests, "get", refuse)
        assert source.fetch(config) == []
    assert len(made) == 1


def test_gupy_reads_a_hundred_jobs_with_one_request(waits: list[float], monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(gupy, "queries_for_source", lambda *_: ["dados"])
    monkeypatch.setattr(gupy, "_workplace_filters", lambda *_: ["remote"])
    asked: list[int] = []

    def get(_url: str, *, params: dict, **_: object) -> requests.Response:
        asked.append(params["limit"])
        items = [{"id": n + 1, "name": "Analista de Dados"} for n in range(params["offset"], min(64, params["offset"] + params["limit"]))]
        return _response(200, json.dumps({"data": items, "pagination": {"total": 64}}).encode())

    assert len(gupy.fetch({"sources": {"gupy": {"max_pages": 2}}}, get=get, sleep=lambda _: None)) == 64
    assert asked == [100]
