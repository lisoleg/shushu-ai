"""飞宫算子测试。"""

import pytest
from app.models.enums import Palace, Hua, SchoolContext
from app.services.fly_operator import FlyOperator


class TestFlyOperator:
    """FlyOperator测试。"""

    def test_fly_lu_default(self) -> None:
        """测试化禄飞宫（步长+1）。"""
        op = FlyOperator(SchoolContext.ZHONGZHOU)
        result = op.fly(Palace.MING, Hua.LU)
        assert result == Palace.XIONGDI  # 0 + 1 = 1

    def test_fly_quan_default(self) -> None:
        """测试化权飞宫（步长+3）。"""
        op = FlyOperator(SchoolContext.ZHONGZHOU)
        result = op.fly(Palace.MING, Hua.QUAN)
        assert result == Palace.ZINV  # 0 + 3 = 3

    def test_fly_ke_default(self) -> None:
        """测试化科飞宫（步长+6）。"""
        op = FlyOperator(SchoolContext.ZHONGZHOU)
        result = op.fly(Palace.MING, Hua.KE)
        assert result == Palace.QIANYI  # 0 + 6 = 6

    def test_fly_ji_default(self) -> None:
        """测试化忌飞宫（步长-2）。"""
        op = FlyOperator(SchoolContext.ZHONGZHOU)
        result = op.fly(Palace.MING, Hua.JI)
        assert result == Palace.FUDE  # 0 - 2 + 12 = 10

    def test_fly_wrap_around(self) -> None:
        """测试飞宫环绕（模12运算）。"""
        op = FlyOperator(SchoolContext.ZHONGZHOU)
        # 父母宫(11) + 1 = 命宫(0)
        result = op.fly(Palace.FUMU, Hua.LU)
        assert result == Palace.MING

    def test_fly_ji_from_low_index(self) -> None:
        """测试化忌从低索引宫位飞出。"""
        op = FlyOperator(SchoolContext.ZHONGZHOU)
        # 兄弟宫(1) - 2 = 父母宫(11)
        result = op.fly(Palace.XIONGDI, Hua.JI)
        assert result == Palace.FUMU  # 1 - 2 + 12 = 11

    def test_step_offset_lu(self) -> None:
        """测试化禄步长。"""
        op = FlyOperator(SchoolContext.ZHONGZHOU)
        assert op.step(Hua.LU) == 1

    def test_step_offset_ji(self) -> None:
        """测试化忌步长。"""
        op = FlyOperator(SchoolContext.ZHONGZHOU)
        assert op.step(Hua.JI) == -2

    def test_feixing_school_rules(self) -> None:
        """测试飞星派步长规则。"""
        op = FlyOperator(SchoolContext.FEIXING)
        assert op.step(Hua.LU) == 1
        assert op.step(Hua.QUAN) == 2
        assert op.step(Hua.KE) == 4
        assert op.step(Hua.JI) == -1

    def test_huimin_school_rules(self) -> None:
        """测试惠民派步长规则。"""
        op = FlyOperator(SchoolContext.HUIMIN)
        assert op.step(Hua.LU) == 2
        assert op.step(Hua.QUAN) == 4
        assert op.step(Hua.KE) == 8
        assert op.step(Hua.JI) == -3
