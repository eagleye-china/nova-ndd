"""Nova 生态集成注册表（占位，不硬依赖）。

法源：``docs/NDD-企业级旗舰版终极落地方案.md`` §6.5 / §7.2。

**修正**：原件把 ``nova-agentic`` / ``nova-orbit`` / ``NovaOS`` 写进接口契约，
实测三者在工作区**均不存在**。本模块只登记真实存在的仓；未立项者列入
``RESERVED``，禁止注册、禁止 import、禁止进依赖。
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ..core.errors import ContractError

__all__ = [
    "ECOSYSTEM",
    "Integration",
    "IntegrationRegistry",
    "NullAdapter",
    "RESERVED",
]


@dataclass(frozen=True, slots=True)
class Integration:
    name: str
    role: str
    real: bool


ECOSYSTEM: tuple[Integration, ...] = (
    Integration("nova-forge", "生成式 GUI / 代码生成", True),
    Integration("nova-idd", "意图门禁工具链 / 降级目标", True),
    Integration("pyside-orbit", "运行时 / 生态插件", True),
    Integration("pyside-nova", "QML 组件库", True),
    Integration("pyside-quasar", "Quasar 组件映射", True),
    Integration("nova-gui", "桌面工作台", True),
    Integration("nova-book", "知识资产", True),
    Integration("nova-agentic", "Agent 执行（未立项）", False),
    Integration("nova-orbit", "插件生态（未立项；真实仓名为 pyside-orbit）", False),
    Integration("NovaOS", "桌面壳（未立项；仅历史 editable 元数据指向）", False),
)

RESERVED: tuple[str, ...] = tuple(i.name for i in ECOSYSTEM if not i.real)
_REAL_NAMES: frozenset[str] = frozenset(i.name for i in ECOSYSTEM if i.real)


class NullAdapter:
    """默认适配器：只记录契约调用，不实际跨仓执行。"""

    __slots__ = ("name",)

    def __init__(self, name: str) -> None:
        self.name = name

    def dispatch(self, contract: str, payload: dict[str, Any]) -> dict[str, Any]:
        return {"status": "not_wired", "target": self.name, "contract": contract}


class IntegrationRegistry:
    """只允许登记真实存在的仓；未立项仓注册即抛错。"""

    __slots__ = ("_adapters",)

    def __init__(self) -> None:
        self._adapters: dict[str, object] = {}

    def register(self, name: str, adapter: object) -> None:
        if name in RESERVED:
            raise ContractError(f"{name} 未立项，禁止注册为依赖（法源 §6.5）")
        if name not in _REAL_NAMES:
            raise ContractError(f"未知生态仓 {name}")
        self._adapters[name] = adapter

    def resolve(self, name: str) -> object:
        if name not in _REAL_NAMES:
            raise ContractError(f"未知生态仓 {name}")
        return self._adapters.get(name, NullAdapter(name))

    def contracts(self) -> tuple[str, ...]:
        return tuple(sorted(_REAL_NAMES))

    def assert_no_phantom_dependency(self) -> None:
        """守卫：未立项仓不得出现在已注册依赖里。"""
        phantoms = [n for n in self._adapters if n in RESERVED]
        if phantoms:
            raise ContractError(f"检测到未立项仓依赖: {phantoms}")
