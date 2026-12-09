"""§6.5 生态集成：只登记真实仓，未立项仓禁止成为依赖。"""
from __future__ import annotations

import pytest

from nova_ndd import (
    ECOSYSTEM,
    RESERVED,
    ContractError,
    IntegrationRegistry,
    NullAdapter,
)


def test_reserved_repositories_are_exactly_the_three_phantoms() -> None:
    assert set(RESERVED) == {"nova-agentic", "nova-orbit", "NovaOS"}


def test_real_repositories_present() -> None:
    real = {i.name for i in ECOSYSTEM if i.real}
    assert {"nova-forge", "nova-idd", "pyside-orbit", "pyside-nova"} <= real
    assert "nova-orbit" not in real


def test_register_reserved_rejected() -> None:
    reg = IntegrationRegistry()
    for name in RESERVED:
        with pytest.raises(ContractError, match="未立项"):
            reg.register(name, NullAdapter(name))


def test_register_unknown_rejected() -> None:
    reg = IntegrationRegistry()
    with pytest.raises(ContractError, match="未知生态仓"):
        reg.register("totally-made-up", NullAdapter("x"))


def test_contracts_only_real_repos() -> None:
    reg = IntegrationRegistry()
    assert all(name not in RESERVED for name in reg.contracts())
    assert "pyside-orbit" in reg.contracts()


def test_null_adapter_dispatch_is_inert() -> None:
    out = NullAdapter("nova-forge").dispatch("render", {"a": 1})
    assert out["status"] == "not_wired"
    assert out["target"] == "nova-forge"
    assert out["contract"] == "render"


def test_resolve_defaults_to_null_adapter() -> None:
    reg = IntegrationRegistry()
    adapter = reg.resolve("nova-forge")
    assert isinstance(adapter, NullAdapter)


def test_register_and_resolve_custom_adapter() -> None:
    reg = IntegrationRegistry()
    custom = NullAdapter("nova-forge")
    reg.register("nova-forge", custom)
    assert reg.resolve("nova-forge") is custom
    reg.assert_no_phantom_dependency()


def test_assert_no_phantom_passes_by_default() -> None:
    IntegrationRegistry().assert_no_phantom_dependency()
