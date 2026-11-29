# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Street composition order in geocoding_service._parse_address_components."""

import pytest

from django_deliverypoints.services.geocoding_service import _parse_address_components


def _components(country: str, number: str | None = "344", route: str | None = "Washington Avenue") -> list[dict]:
    items = [{"types": ["country"], "long_name": "X", "short_name": country}]
    if number:
        items.append({"types": ["street_number"], "long_name": number, "short_name": number})
    if route:
        items.append({"types": ["route"], "long_name": route, "short_name": route})
    return items


@pytest.mark.parametrize(
    ("country", "expected"),
    [
        ("US", "344 Washington Avenue"),
        ("GB", "344 Washington Avenue"),
        ("PL", "Washington Avenue 344"),
        ("DE", "Washington Avenue 344"),
    ],
)
def test_street_order_by_country(country, expected):
    assert _parse_address_components(_components(country))["street"] == expected


def test_no_street_number_gives_route_only():
    assert _parse_address_components(_components("US", number=None))["street"] == "Washington Avenue"


def test_no_route_gives_number_only():
    assert _parse_address_components(_components("US", route=None))["street"] == "344"


def test_setting_override_changes_order(settings):
    settings.DELIVERYPOINTS_STREET_NUMBER_FIRST_COUNTRIES = ["PL"]
    assert _parse_address_components(_components("PL"))["street"] == "344 Washington Avenue"
    assert _parse_address_components(_components("US"))["street"] == "Washington Avenue 344"


def test_number_and_route_are_not_leaked_into_result():
    result = _parse_address_components(_components("US"))
    assert "street_number" not in result
    assert "route" not in result
