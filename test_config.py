import pytest
from argparse import Namespace
from config import parse_cli_args, get_access_token


def test_parse_cli_args_all_options():
    args = [
        "-k",
        "token123",
        "-u",
        "alice",
        "-ds",
        "2024-01-01",
        "-de",
        "2024-12-31",
        "-g",
        "mygroup/subgroup",
    ]
    parsed = parse_cli_args(args)
    assert parsed.access_token == "token123"
    assert parsed.username == "alice"
    assert parsed.start_date == "2024-01-01"
    assert parsed.end_date == "2024-12-31"
    assert parsed.group == "mygroup/subgroup"


def test_parse_cli_args_minimal():
    args = ["-g", "mygroup"]
    parsed = parse_cli_args(args)
    assert parsed.group == "mygroup"
    assert parsed.access_token is None
    assert parsed.username is None
    assert parsed.start_date is None
    assert parsed.end_date is None


def test_get_access_token_from_args(monkeypatch):
    args = Namespace(
        access_token="abc", username=None, start_date=None, end_date=None, group="g"
    )
    monkeypatch.delenv("GITLAB_EXTRACTOR_TOKEN", raising=False)
    assert get_access_token(args) == "abc"


def test_get_access_token_from_env(monkeypatch):
    args = Namespace(
        access_token=None, username=None, start_date=None, end_date=None, group="g"
    )
    monkeypatch.setenv("GITLAB_EXTRACTOR_TOKEN", "envtoken")
    assert get_access_token(args) == "envtoken"
    monkeypatch.delenv("GITLAB_EXTRACTOR_TOKEN", raising=False)


def test_get_access_token_missing(monkeypatch):
    args = Namespace(
        access_token=None, username=None, start_date=None, end_date=None, group="g"
    )
    monkeypatch.delenv("GITLAB_EXTRACTOR_TOKEN", raising=False)
    with pytest.raises(Exception):
        get_access_token(args)
