"""矛盾检测测试 - ContradictionDetector."""

import pytest
from app.models.enums import Palace, Hua, Tiangan, SchoolContext
from app.models.palace_content import PalaceContent, FlyingHuaRecord
from app.models.chart import Chart
from app.services.contradiction import ContradictionDetector


def _make_chart_for_school(school: SchoolContext, born_tiangan: Tiangan = Tiangan.JIA) -> Chart:
    """创建指定流派的测试命盘。"""
    chart = Chart(bornTiangan=born_tiangan, school=school)
    # 简单填充十二宫
    chart.set_palace(Palace.MING, PalaceContent(
        mainStars=["廉贞"],
        selfHua=[Hua.LU],
        tiangan=Tiangan.JIA,
    ))
    chart.set_palace(Palace.XIONGDI, PalaceContent(
        mainStars=["破军"],
        selfHua=[Hua.QUAN],
        tiangan=Tiangan.YI,
    ))
    chart.set_palace(Palace.FUCI, PalaceContent(
        mainStars=["武曲"],
        selfHua=[Hua.KE],
        tiangan=Tiangan.BING,
    ))
    chart.set_palace(Palace.ZINV, PalaceContent(
        mainStars=["太阳"],
        selfHua=[Hua.JI],
        tiangan=Tiangan.DING,
    ))
    for palace in Palace:
        if palace not in chart.palaces:
            chart.set_palace(palace, PalaceContent(tiangan=Tiangan.JIA))
    return chart


class TestContradictionDetector:
    """ContradictionDetector测试。"""

    def test_detect_no_contradiction_same_chart(self) -> None:
        """测试相同命盘无矛盾。"""
        chart = _make_chart_for_school(SchoolContext.ZHONGZHOU)
        # 两个相同流派的命盘
        charts = {
            SchoolContext.ZHONGZHOU: chart,
            SchoolContext.FEIXING: chart,  # 相同内容
        }
        result = ContradictionDetector.detect(charts)
        # selfHua完全相同，所以不应有selfHua差异
        self_hua_diffs = [c for c in result["contradictions"] if c["type"] == "selfHua_difference"]
        assert len(self_hua_diffs) == 0

    def test_detect_contradiction_different_charts(self) -> None:
        """测试不同命盘有矛盾。"""
        chart1 = _make_chart_for_school(SchoolContext.ZHONGZHOU)
        chart2 = _make_chart_for_school(SchoolContext.FEIXING)
        # 修改chart2使某宫的selfHua不同
        chart2.set_palace(Palace.MING, PalaceContent(
            mainStars=["紫微"],
            selfHua=[Hua.KE],  # 不同的四化
            tiangan=Tiangan.JIA,
        ))
        charts = {
            SchoolContext.ZHONGZHOU: chart1,
            SchoolContext.FEIXING: chart2,
        }
        result = ContradictionDetector.detect(charts)
        assert result["hasContradiction"] is True
        assert result["contradictionCount"] > 0

    def test_detect_returns_school_names(self) -> None:
        """测试矛盾检测返回对比的流派名称。"""
        charts = {
            SchoolContext.ZHONGZHOU: _make_chart_for_school(SchoolContext.ZHONGZHOU),
            SchoolContext.FEIXING: _make_chart_for_school(SchoolContext.FEIXING),
        }
        result = ContradictionDetector.detect(charts)
        assert "中州派" in result["comparedSchools"]
        assert "飞星派" in result["comparedSchools"]

    def test_detect_flying_hua_difference(self) -> None:
        """测试飞宫化差异检测。"""
        chart1 = _make_chart_for_school(SchoolContext.ZHONGZHOU)
        chart2 = _make_chart_for_school(SchoolContext.FEIXING)
        # 给chart1添加飞宫化
        pc1 = chart1.get_palace(Palace.CAIBO)
        pc1.flyingHua.append(FlyingHuaRecord(source="命宫", hua=Hua.LU))
        charts = {
            SchoolContext.ZHONGZHOU: chart1,
            SchoolContext.FEIXING: chart2,
        }
        result = ContradictionDetector.detect(charts)
        fh_diffs = [c for c in result["contradictions"] if c["type"] == "flyingHua_difference"]
        assert len(fh_diffs) > 0


class TestLocalConsistency:
    """局部一致性检查测试。"""

    def test_consistent_chart(self) -> None:
        """测试无重复四化标记的命盘是一致的。"""
        chart = _make_chart_for_school(SchoolContext.ZHONGZHOU)
        result = ContradictionDetector.check_local_consistency(chart)
        assert result["consistent"] is True
        assert result["inconsistencyCount"] == 0

    def test_inconsistent_duplicate_hua(self) -> None:
        """测试有重复四化标记的命盘不一致。"""
        chart = Chart(bornTiangan=Tiangan.JIA)
        # 命宫有两个化禄（重复）
        chart.set_palace(Palace.MING, PalaceContent(
            mainStars=["廉贞"],
            selfHua=[Hua.LU],
            tiangan=Tiangan.JIA,
        ))
        # 添加飞入化禄（与自化重复）
        pc = chart.get_palace(Palace.MING)
        pc.flyingHua.append(FlyingHuaRecord(source="兄弟宫", hua=Hua.LU))
        for palace in Palace:
            if palace not in chart.palaces:
                chart.set_palace(palace, PalaceContent(tiangan=Tiangan.JIA))

        result = ContradictionDetector.check_local_consistency(chart)
        assert result["consistent"] is False
        assert result["inconsistencyCount"] > 0
        # 检查不一致记录包含重复的禄化
        dup_hua = [i for i in result["inconsistencies"] if i["hua"] == "禄"]
        assert len(dup_hua) > 0

    def test_all_hua_types_no_duplicate(self) -> None:
        """测试四种四化各出现一次时一致。"""
        chart = Chart(bornTiangan=Tiangan.JIA)
        chart.set_palace(Palace.MING, PalaceContent(
            mainStars=["廉贞"],
            selfHua=[Hua.LU, Hua.QUAN, Hua.KE, Hua.JI],
            tiangan=Tiangan.JIA,
        ))
        for palace in Palace:
            if palace not in chart.palaces:
                chart.set_palace(palace, PalaceContent(tiangan=Tiangan.JIA))
        # 四种四化各出现一次，不应该有重复
        result = ContradictionDetector.check_local_consistency(chart)
        assert result["consistent"] is True
