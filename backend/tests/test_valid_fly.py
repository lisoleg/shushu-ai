"""ValidFly验证器测试。"""

import pytest
from app.models.enums import Palace, Hua, Tiangan, SchoolContext
from app.models.palace_content import PalaceContent, FlyingHuaRecord
from app.models.chart import Chart
from app.services.fly_operator import FlyOperator
from app.services.valid_fly import ValidFlyChecker


def _make_chart_with_hua() -> Chart:
    """创建一个含四化标记的测试命盘。"""
    chart = Chart(bornTiangan=Tiangan.JIA)
    # 命宫含化禄
    chart.set_palace(Palace.MING, PalaceContent(
        mainStars=["廉贞"],
        selfHua=[Hua.LU],
        tiangan=Tiangan.JIA,
    ))
    # 兄弟宫含化忌
    chart.set_palace(Palace.XIONGDI, PalaceContent(
        mainStars=["太阳"],
        selfHua=[Hua.JI],
        tiangan=Tiangan.YI,
    ))
    # 其他宫位填充
    for palace in Palace:
        if palace not in chart.palaces:
            chart.set_palace(palace, PalaceContent(tiangan=Tiangan.JIA))
    return chart


class TestValidFlyChecker:
    """ValidFlyChecker测试。"""

    def test_valid_fly_all_conditions_met(self) -> None:
        """测试三条件全部满足。"""
        chart = _make_chart_with_hua()
        op = FlyOperator(SchoolContext.ZHONGZHOU)
        checker = ValidFlyChecker(op)
        # 命宫化禄→兄弟宫，步长+1
        result = checker.check(chart, Palace.MING, Hua.LU, Palace.XIONGDI)
        assert result.source_has_hua is True
        assert result.target_neq_source is True
        assert result.step_matches is True
        assert result.valid is True

    def test_source_no_hua(self) -> None:
        """测试源宫无四化标记。"""
        chart = _make_chart_with_hua()
        op = FlyOperator(SchoolContext.ZHONGZHOU)
        checker = ValidFlyChecker(op)
        # 财帛宫没有化禄
        result = checker.check(chart, Palace.CAIBO, Hua.LU, Palace.JIE)
        assert result.source_has_hua is False
        assert result.valid is False

    def test_target_eq_source(self) -> None:
        """测试目标宫等于源宫。"""
        chart = _make_chart_with_hua()
        op = FlyOperator(SchoolContext.ZHONGZHOU)
        checker = ValidFlyChecker(op)
        # 假设飞宫后目标是自身（不会在正常步长下发生，但测试逻辑）
        result = checker.check(chart, Palace.MING, Hua.LU, Palace.MING)
        assert result.target_neq_source is False
        assert result.valid is False

    def test_step_not_match(self) -> None:
        """测试步长不匹配。"""
        chart = _make_chart_with_hua()
        op = FlyOperator(SchoolContext.ZHONGZHOU)
        checker = ValidFlyChecker(op)
        # 化禄步长+1，但声称目标是疾厄宫(5)
        result = checker.check(chart, Palace.MING, Hua.LU, Palace.JIE)
        assert result.step_matches is False
        assert result.valid is False

    def test_ji_fly_valid(self) -> None:
        """测试化忌飞宫验证。"""
        chart = _make_chart_with_hua()
        op = FlyOperator(SchoolContext.ZHONGZHOU)
        checker = ValidFlyChecker(op)
        # 兄弟宫(1)化忌，步长-2 → (1-2+12)=11=父母宫
        result = checker.check(chart, Palace.XIONGDI, Hua.JI, Palace.FUMU)
        assert result.source_has_hua is True
        assert result.target_neq_source is True
        assert result.step_matches is True
        assert result.valid is True
