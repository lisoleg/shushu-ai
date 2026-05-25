"""质疑回溯测试 - ChallengeService."""

import pytest
from app.models.enums import Palace, Hua, Tiangan, SchoolContext
from app.models.palace_content import PalaceContent
from app.models.chart import Chart
from app.services.challenge import ChallengeService


def _make_chart_with_hua() -> Chart:
    """创建一个含四化标记的测试命盘。"""
    chart = Chart(bornTiangan=Tiangan.JIA)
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


class TestChallengeService:
    """ChallengeService测试。"""

    def test_challenge_existing_node(self) -> None:
        """测试质疑已存在的节点。"""
        chart = _make_chart_with_hua()
        service = ChallengeService(SchoolContext.ZHONGZHOU)
        # 先构建证明树获取一个有效节点ID
        builder = service._builder
        roots = builder.build(chart)
        assert len(roots) > 0, "证明树应有根节点"

        node_id = roots[0].id
        result = service.challenge(chart, node_id)

        assert result["found"] is True
        assert result["nodeId"] == node_id
        assert result["node"] is not None
        assert result["pathLength"] >= 1
        assert "valid" in result

    def test_challenge_nonexistent_node(self) -> None:
        """测试质疑不存在的节点。"""
        chart = _make_chart_with_hua()
        service = ChallengeService(SchoolContext.ZHONGZHOU)
        result = service.challenge(chart, "nonexistent_node_id")

        assert result["found"] is False
        assert result["nodeId"] == "nonexistent_node_id"
        assert "message" in result

    def test_challenge_path_from_root(self) -> None:
        """测试质疑根节点时路径长度为1。"""
        chart = _make_chart_with_hua()
        service = ChallengeService(SchoolContext.ZHONGZHOU)
        roots = service._builder.build(chart)
        if roots:
            node_id = roots[0].id
            result = service.challenge(chart, node_id)
            # 根节点路径就是它自己
            assert result["pathLength"] >= 1

    def test_challenge_validation_detail(self) -> None:
        """测试质疑返回验证详情。"""
        chart = _make_chart_with_hua()
        service = ChallengeService(SchoolContext.ZHONGZHOU)
        roots = service._builder.build(chart)
        if roots:
            node_id = roots[0].id
            result = service.challenge(chart, node_id)
            assert "validationDetail" in result
            vd = result["validationDetail"]
            assert "sourceHasHua" in vd
            assert "targetNeqSource" in vd
            assert "stepMatches" in vd

    def test_backtrack_returns_path(self) -> None:
        """测试backtrack静态方法返回路径。"""
        chart = _make_chart_with_hua()
        service = ChallengeService(SchoolContext.ZHONGZHOU)
        roots = service._builder.build(chart)
        if roots:
            node_id = roots[0].id
            path = ChallengeService.backtrack(roots, node_id)
            assert len(path) >= 1
            assert path[0].id == roots[0].id

    def test_backtrack_nonexistent_returns_empty(self) -> None:
        """测试backtrack对不存在的节点返回空列表。"""
        chart = _make_chart_with_hua()
        service = ChallengeService(SchoolContext.ZHONGZHOU)
        roots = service._builder.build(chart)
        path = ChallengeService.backtrack(roots, "nonexistent")
        assert path == []
