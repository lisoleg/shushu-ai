"""四化守恒检验测试。"""

import pytest
from app.models.enums import Palace, Hua, Tiangan, SchoolContext
from app.models.palace_content import PalaceContent, FlyingHuaRecord
from app.models.chart import Chart
from app.services.conservation import ConservationChecker


def _make_conserved_chart() -> Chart:
    """创建一个四化守恒的测试命盘。"""
    chart = Chart(bornTiangan=Tiangan.JIA)
    # 甲干四化：禄-廉贞, 权-破军, 科-武曲, 忌-太阳
    # 在4个不同宫位放置生年四化
    chart.set_palace(Palace.MING, PalaceContent(
        mainStars=["廉贞"],
        selfHua=[Hua.LU],
        tiangan=Tiangan.JIA,
    ))
    chart.set_palace(Palace.XIONGDI, PalaceContent(
        mainStars=["破军"],
        selfHua=[Hua.QUAN],
        tiangan=Tiangan.JIA,
    ))
    chart.set_palace(Palace.FUCI, PalaceContent(
        mainStars=["武曲"],
        selfHua=[Hua.KE],
        tiangan=Tiangan.JIA,
    ))
    chart.set_palace(Palace.ZINV, PalaceContent(
        mainStars=["太阳"],
        selfHua=[Hua.JI],
        tiangan=Tiangan.JIA,
    ))
    for palace in Palace:
        if palace not in chart.palaces:
            chart.set_palace(palace, PalaceContent(tiangan=Tiangan.JIA))
    return chart


class TestConservationChecker:
    """ConservationChecker测试。"""

    def test_conserved_chart(self) -> None:
        """测试守恒命盘。"""
        chart = _make_conserved_chart()
        result = ConservationChecker.check(chart)
        assert result["bornConserved"] is True
        assert result["bornHuaCount"] == 4

    def test_hua_by_type(self) -> None:
        """测试各类型四化计数。"""
        chart = _make_conserved_chart()
        result = ConservationChecker.check(chart)
        hua_by_type = result["huaByType"]
        assert hua_by_type["禄"] >= 1
        assert hua_by_type["权"] >= 1
        assert hua_by_type["科"] >= 1
        assert hua_by_type["忌"] >= 1

    def test_chart_with_flying_hua(self) -> None:
        """测试含飞宫化的命盘。"""
        chart = _make_conserved_chart()
        # 添加飞宫化标记
        pc = chart.get_palace(Palace.CAIBO)
        pc.flyingHua.append(FlyingHuaRecord(source="命宫", hua=Hua.LU))
        pc.flyingHua.append(FlyingHuaRecord(source="兄弟宫", hua=Hua.QUAN))

        result = ConservationChecker.check(chart)
        assert result["flyingHuaCount"] == 2
        assert result["totalHuaCount"] == 6

    def test_empty_chart(self) -> None:
        """测试空命盘。"""
        chart = Chart(bornTiangan=Tiangan.JIA)
        for palace in Palace:
            chart.set_palace(palace, PalaceContent(tiangan=Tiangan.JIA))
        result = ConservationChecker.check(chart)
        assert result["bornHuaCount"] == 0
        assert result["bornConserved"] is False
