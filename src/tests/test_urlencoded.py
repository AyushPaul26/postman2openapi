import json

import pytest

from postman2openapi import PostmanToOpenAPIConverter


def convert_body(body):
    collection = {
        "info": {"name": "Example"},
        "item": [
            {
                "name": "Submit",
                "request": {
                    "method": "POST",
                    "url": {"path": ["submit"]},
                    "body": body,
                },
            }
        ],
    }
    return PostmanToOpenAPIConverter().parse_postman_collection(collection)


@pytest.mark.parametrize(
    "fields, properties",
    [
        (
            [
                {"key": "name", "value": "Alice", "description": "Your name"},
                {"key": "count", "value": "123", "disabled": False},
                {"key": "ignored", "value": "x", "disabled": True},
                {"key": "password", "value": "fictional-secret"},
                {"key": "note", "description": {"content": "Optional note"}},
            ],
            {
                "name": {"type": "string", "description": "Your name"},
                "count": {"type": "string", "description": ""},
                "password": {"type": "string", "description": ""},
                "note": {"type": "string", "description": "Optional note"},
            },
        ),
        (
            [{"key": "hidden", "disabled": True}],
            {},
        ),
        ([], {}),
    ],
)
def test_urlencoded_body(fields, properties):
    spec = convert_body({"mode": "urlencoded", "urlencoded": fields})
    assert spec["paths"]["/submit"]["post"]["requestBody"] == {
        "required": True,
        "content": {
            "application/x-www-form-urlencoded": {
                "schema": {"type": "object", "properties": properties}
            }
        },
    }
    assert "fictional-secret" not in json.dumps(spec)


def test_urlencoded_missing_fields():
    spec = convert_body({"mode": "urlencoded"})
    content = spec["paths"]["/submit"]["post"]["requestBody"]["content"]
    assert content.get("application/x-www-form-urlencoded", {}).get("schema") == {
        "type": "object",
        "properties": {},
    }


def test_multipart_body_still_supported():
    spec = convert_body({
        "mode": "formdata",
        "formdata": [{"key": "name", "description": "Your name"}],
    })
    content = spec["paths"]["/submit"]["post"]["requestBody"]["content"]
    assert content == {
        "multipart/form-data": {
            "schema": {
                "type": "object",
                "properties": {"name": {"type": "string", "description": "Your name"}},
            }
        }
    }
