import json
from datetime import datetime

from sqlalchemy import inspect


def model_to_dict(obj) -> dict:
    if obj is None:
        return {}
    snapshot = {}
    for c in inspect(obj).mapper.column_attrs:
        if c.key in obj.__dict__:
            snapshot[c.key] = obj.__dict__[c.key]
    return snapshot


def to_json(value) -> str:
    if value is None:
        return ""
    if isinstance(value, dict):
        return json.dumps(value, default=str)
    if isinstance(value, str):
        return value
    return json.dumps(model_to_dict(value), default=str)


def iso(value):
    if isinstance(value, datetime):
        return value.isoformat()
    return value
