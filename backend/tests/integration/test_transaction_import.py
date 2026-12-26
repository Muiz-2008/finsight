"""Covers a real bug: every CSV import failed with a 500. The importer
built Transaction objects without a currency, and the bulk INSERT passed
that None explicitly. The model's default="USD" only applies on an ORM
flush, so Postgres rejected the NULL in a NOT NULL column.

Also pins the report counts, which came from an unreliable rowcount (-1).
"""

from pathlib import Path

import pytest

SAMPLE_CSV = Path(__file__).parents[3] / "docs" / "sample_transactions.csv"


def _register_and_login(client, email: str) -> dict:
    credentials = {"email": email, "password": "correcthorsebatterystaple"}
    client.post("/api/v1/auth/register", json=credentials)
    login = client.post(
        "/api/v1/auth/login",
        data={"username": email, "password": credentials["password"]},
    )
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def _import_sample(client, headers: dict, account_id: str):
    return client.post(
        "/api/v1/transactions/import",
        data={"account_id": account_id},
        files={"file": ("sample.csv", SAMPLE_CSV.read_bytes(), "text/csv")},
        headers=headers,
    )


@pytest.mark.parametrize("currency", ["USD", "EUR"])
def test_import_uses_account_currency_and_skips_duplicates(client, currency):
    headers = _register_and_login(client, "alice@example.com")
    account = client.post(
        "/api/v1/accounts",
        json={"name": "Checking", "account_type": "checking", "currency": currency},
        headers=headers,
    ).json()["id"]

    first = _import_sample(client, headers, account)
    assert first.status_code == 200
    assert first.json() == {
        "total_rows": 17,
        "imported": 17,
        "duplicates": 0,
        "invalid": 0,
        "errors": [],
    }

    items = client.get("/api/v1/transactions", headers=headers).json()["items"]
    assert len(items) == 17
    assert {item["currency"] for item in items} == {currency}
    assert all(item["category_id"] for item in items)

    second = _import_sample(client, headers, account)
    assert second.json()["imported"] == 0
    assert second.json()["duplicates"] == 17
