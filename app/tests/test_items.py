# app/tests/test_items.py
from collections.abc import Awaitable, Callable
from decimal import Decimal
from typing import Any

import pytest
from httpx import AsyncClient

from app.models.user import User

pytestmark = pytest.mark.asyncio

BASE = "/api/v1/items"
Headers = dict[str, str]
MakeUser = Callable[..., Awaitable[User]]
AuthFor = Callable[..., Headers]


def _payload(name: str = "Keyboard", price: str = "49.90") -> dict[str, Any]:
    return {"name": name, "price": price, "description": "Hot-swap"}


async def _create(client: AsyncClient, headers: Headers, name: str = "Keyboard") -> dict[str, Any]:
    res = await client.post(BASE, json=_payload(name=name), headers=headers)
    assert res.status_code == 201, res.text
    return res.json()


async def test_create_and_read_back(client: AsyncClient, make_user: MakeUser, auth_for: AuthFor) -> None:
    alice = await make_user("alice@example.com")
    headers = auth_for(alice, tenant_id="tenant-a")

    created = await _create(client, headers)
    assert created["version"] == 1
    assert Decimal(str(created["price"])) == Decimal("49.90")

    res = await client.get(f"{BASE}/{created['id']}", headers=headers)
    assert res.status_code == 200
    assert res.json()["name"] == "Keyboard"


async def test_duplicate_name_in_same_tenant_is_conflict(
    client: AsyncClient, make_user: MakeUser, auth_for: AuthFor
) -> None:
    bob = await make_user("bob@example.com")
    headers = auth_for(bob, tenant_id="tenant-a")
    await _create(client, headers, name="Mouse")

    res = await client.post(BASE, json=_payload(name="Mouse"), headers=headers)
    assert res.status_code == 409
    assert res.json()["error"]["code"] == "conflict"


async def test_same_name_is_allowed_across_tenants(
    client: AsyncClient, make_user: MakeUser, auth_for: AuthFor
) -> None:
    carol = await make_user("carol@example.com")
    dave = await make_user("dave@example.com")
    await _create(client, auth_for(carol, tenant_id="tenant-a"), name="Shared")
    await _create(client, auth_for(dave, tenant_id="tenant-b"), name="Shared")


async def test_other_tenant_gets_not_found_for_read_update_and_delete(
    client: AsyncClient, make_user: MakeUser, auth_for: AuthFor
) -> None:
    owner = await make_user("owner@example.com")
    intruder = await make_user("intruder@example.com")
    item = await _create(client, auth_for(owner, tenant_id="tenant-a"))
    intruder_headers = auth_for(intruder, tenant_id="tenant-b", roles=["admin"])
    url = f"{BASE}/{item['id']}"

    assert (await client.get(url, headers=intruder_headers)).status_code == 404
    patch = await client.patch(url, json={"version": 1, "name": "Hacked"}, headers=intruder_headers)
    assert patch.status_code == 404
    assert (await client.delete(url, headers=intruder_headers)).status_code == 404


async def test_list_is_tenant_scoped_and_paginated(
    client: AsyncClient, make_user: MakeUser, auth_for: AuthFor
) -> None:
    alice = await make_user("list-a@example.com")
    bob = await make_user("list-b@example.com")
    headers_a = auth_for(alice, tenant_id="tenant-a")
    headers_b = auth_for(bob, tenant_id="tenant-b")
    for name in ("A1", "A2", "A3"):
        await _create(client, headers_a, name=name)
    await _create(client, headers_b, name="B1")

    page = (await client.get(BASE, params={"limit": 2, "offset": 0}, headers=headers_a)).json()
    assert page["total"] == 3
    assert len(page["items"]) == 2
    assert all(i["name"].startswith("A") for i in page["items"])

    other = (await client.get(BASE, headers=headers_b)).json()
    assert other["total"] == 1


async def test_update_bumps_version_and_rejects_stale_version(
    client: AsyncClient, make_user: MakeUser, auth_for: AuthFor
) -> None:
    user = await make_user("version@example.com")
    headers = auth_for(user, tenant_id="tenant-a")
    item = await _create(client, headers)
    url = f"{BASE}/{item['id']}"

    ok = await client.patch(url, json={"version": 1, "price": "59.00"}, headers=headers)
    assert ok.status_code == 200
    assert ok.json()["version"] == 2

    stale = await client.patch(url, json={"version": 1, "price": "1.00"}, headers=headers)
    assert stale.status_code == 409


async def test_rename_to_existing_name_is_conflict(
    client: AsyncClient, make_user: MakeUser, auth_for: AuthFor
) -> None:
    user = await make_user("rename@example.com")
    headers = auth_for(user, tenant_id="tenant-a")
    await _create(client, headers, name="One")
    two = await _create(client, headers, name="Two")

    res = await client.patch(f"{BASE}/{two['id']}", json={"version": 1, "name": "One"}, headers=headers)
    assert res.status_code == 409


async def test_delete_requires_admin_role(client: AsyncClient, make_user: MakeUser, auth_for: AuthFor) -> None:
    member = await make_user("member@example.com")
    admin = await make_user("admin@example.com")
    item = await _create(client, auth_for(member, tenant_id="tenant-a"))
    url = f"{BASE}/{item['id']}"

    forbidden = await client.delete(url, headers=auth_for(member, tenant_id="tenant-a"))
    assert forbidden.status_code == 403

    deleted = await client.delete(url, headers=auth_for(admin, tenant_id="tenant-a", roles=["admin"]))
    assert deleted.status_code == 204

    assert (await client.get(url, headers=auth_for(member, tenant_id="tenant-a"))).status_code == 404


async def test_missing_token_is_401(client: AsyncClient) -> None:
    res = await client.get(BASE)
    assert res.status_code == 401


async def test_tenant_header_cannot_override_token_claim(
    client: AsyncClient, make_user: MakeUser, auth_for: AuthFor
) -> None:
    user = await make_user("spoof@example.com")
    headers = auth_for(user, tenant_id="tenant-a")
    await _create(client, headers, name="Pinned")

    spoofed = {**headers, "X-Tenant-Id": "tenant-b"}
    page = (await client.get(BASE, headers=spoofed)).json()
    assert page["total"] == 1


async def test_invalid_payloads_are_rejected(client: AsyncClient, make_user: MakeUser, auth_for: AuthFor) -> None:
    user = await make_user("validation@example.com")
    headers = auth_for(user, tenant_id="tenant-a")
    item = await _create(client, headers)

    assert (await client.post(BASE, json=_payload(price="0"), headers=headers)).status_code == 422
    assert (await client.post(BASE, json=_payload(price="1.001"), headers=headers)).status_code == 422
    assert (await client.post(BASE, json={**_payload(), "is_admin": True}, headers=headers)).status_code == 422
    null_name = await client.patch(f"{BASE}/{item['id']}", json={"version": 1, "name": None}, headers=headers)
    assert null_name.status_code == 422


async def test_inactive_user_token_is_rejected(client: AsyncClient, make_user: MakeUser, auth_for: AuthFor) -> None:
    user = await make_user("inactive@example.com", is_active=False)
    res = await client.get(BASE, headers=auth_for(user, tenant_id="tenant-a"))
    assert res.status_code == 401
