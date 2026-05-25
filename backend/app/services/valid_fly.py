"""ValidFly验证器 - ValidFlyChecker.

验证飞宫操作的三条件：
1. source_has_hua: 源宫含hua标记
2. target_neq_source: 目标宫≠源宫
3. step_matches: Step计算的目标宫与传入的tgt一致
"""

from dataclasses import dataclass
from typing import Dict, Any

from app.models.enums import Palace, Hua, SchoolContext
from app.models.chart import Chart
from app.models.palace_content import PalaceContent
from app.services.fly_operator import FlyOperator


@dataclass
class ValidFlyResult:
    """ValidFly验证结果。"""

    valid: bool
    source_has_hua: bool
    target_neq_source: bool
    step_matches: bool

    def to_dict(self) -> Dict[str, Any]:
        """序列化为字典。"""
        return {
            "valid": self.valid,
            "sourceHasHua": self.source_has_hua,
            "targetNeqSource": self.target_neq_source,
            "stepMatches": self.step_matches,
        }


class ValidFlyChecker:
    """ValidFly三条件验证器。"""

    def __init__(self, fly_operator: FlyOperator) -> None:
        """初始化验证器。

        Args:
            fly_operator: 飞宫算子实例
        """
        self._fly_op = fly_operator

    def check(
        self, chart: Chart, source: Palace, hua: Hua, target: Palace
    ) -> ValidFlyResult:
        """验证飞宫操作的合法性。

        Args:
            chart: 命盘数据
            source: 源宫位
            hua: 四化类型
            target: 声称的目标宫位

        Returns:
            ValidFlyResult: 包含三条件验证结果的验证结果
        """
        c1 = self._check_source_has_hua(chart, source, hua)
        c2 = self._check_target_neq_source(source, target)
        c3 = self._check_step_matches(source, hua, target)
        return ValidFlyResult(
            valid=c1 and c2 and c3,
            source_has_hua=c1,
            target_neq_source=c2,
            step_matches=c3,
        )

    def _check_source_has_hua(
        self, chart: Chart, source: Palace, hua: Hua
    ) -> bool:
        """条件1：源宫含hua标记（selfHua或flyingHua中有该hua）。"""
        pc: PalaceContent = chart.get_palace(source)
        return pc.has_hua(hua)

    @staticmethod
    def _check_target_neq_source(source: Palace, target: Palace) -> bool:
        """条件2：目标宫≠源宫。"""
        return target != source

    def _check_step_matches(
        self, source: Palace, hua: Hua, target: Palace
    ) -> bool:
        """条件3：Step(hua, school)计算的目标宫与传入的target一致。"""
        computed_target = self._fly_op.fly(source, hua)
        return computed_target == target
