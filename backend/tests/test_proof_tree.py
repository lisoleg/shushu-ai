"""证明树构建测试 - ProofTreeBuilder."""

import pytest
from app.models.enums import Palace, Hua, Tiangan, SchoolContext
from app.models.palace_content import PalaceContent, FlyingHuaRecord
from app.models.chart import Chart
from app.models.proof_tree import ProofTreeNode, ValidationDetail
from app.services.proof_tree import ProofTreeBuilder, MAX_DEPTH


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


class TestProofTreeBuild:
    """证明树构建测试。"""

    def test_build_returns_roots(self) -> None:
        """测试证明树构建返回根节点列表。"""
        chart = _make_chart_with_hua()
        builder = ProofTreeBuilder(SchoolContext.ZHONGZHOU)
        roots = builder.build(chart)
        assert len(roots) > 0, "证明树应有根节点"

    def test_root_node_structure(self) -> None:
        """测试根节点结构完整。"""
        chart = _make_chart_with_hua()
        builder = ProofTreeBuilder(SchoolContext.ZHONGZHOU)
        roots = builder.build(chart)
        for root in roots:
            assert isinstance(root, ProofTreeNode)
            assert root.source in Palace
            assert root.hua in Hua
            assert root.target in Palace
            assert isinstance(root.valid, bool)
            assert isinstance(root.step_offset, int)

    def test_root_count_matches_hua(self) -> None:
        """测试根节点数等于含四化标记的宫位数。"""
        chart = _make_chart_with_hua()
        builder = ProofTreeBuilder(SchoolContext.ZHONGZHOU)
        roots = builder.build(chart)
        # 4个宫各有1个四化标记，所以应有4个根节点
        assert len(roots) == 4, f"根节点数应为4，实际为{len(roots)}"

    def test_node_has_validation_detail(self) -> None:
        """测试节点包含ValidFly验证详情。"""
        chart = _make_chart_with_hua()
        builder = ProofTreeBuilder(SchoolContext.ZHONGZHOU)
        roots = builder.build(chart)
        for root in roots:
            assert isinstance(root.validation_detail, ValidationDetail)
            assert isinstance(root.validation_detail.source_has_hua, bool)
            assert isinstance(root.validation_detail.target_neq_source, bool)
            assert isinstance(root.validation_detail.step_matches, bool)


class TestProofTreeDepthLimit:
    """递归深度限制测试。"""

    def test_max_depth_is_12(self) -> None:
        """测试最大递归深度为12。"""
        assert MAX_DEPTH == 12

    def test_depth_not_exceeded(self) -> None:
        """测试证明树深度不超过最大值。"""
        chart = _make_chart_with_hua()
        builder = ProofTreeBuilder(SchoolContext.ZHONGZHOU)
        roots = builder.build(chart)

        def get_max_depth(node: ProofTreeNode, current: int = 0) -> int:
            """递归获取最大深度。"""
            if not node.children:
                return current
            return max(get_max_depth(c, current + 1) for c in node.children)

        for root in roots:
            max_d = get_max_depth(root)
            assert max_d < MAX_DEPTH, f"深度{max_d}超过最大值{MAX_DEPTH}"


class TestProofTreeLoopDetection:
    """环路检测测试。"""

    def test_loop_stops_recursion(self) -> None:
        """测试遇到环路时停止递归。"""
        # 创建一个可能产生环路的情况：命宫有化禄，兄弟宫也有化禄
        chart = Chart(bornTiangan=Tiangan.JIA)
        chart.set_palace(Palace.MING, PalaceContent(
            mainStars=["廉贞"],
            selfHua=[Hua.LU],
            tiangan=Tiangan.JIA,
        ))
        # 兄弟宫有化禄（命宫飞禄的目标）
        chart.set_palace(Palace.XIONGDI, PalaceContent(
            mainStars=["天机"],
            selfHua=[Hua.LU],
            tiangan=Tiangan.YI,
        ))
        for palace in Palace:
            if palace not in chart.palaces:
                chart.set_palace(palace, PalaceContent(tiangan=Tiangan.JIA))

        builder = ProofTreeBuilder(SchoolContext.ZHONGZHOU)
        # 构建不应无限循环
        roots = builder.build(chart)
        assert len(roots) > 0, "证明树应有根节点"


class TestProofTreeNodeId:
    """节点ID格式测试。"""

    def test_node_id_format(self) -> None:
        """测试节点ID格式为"宫名_四化_深度"。"""
        chart = _make_chart_with_hua()
        builder = ProofTreeBuilder(SchoolContext.ZHONGZHOU)
        roots = builder.build(chart)
        for root in roots:
            parts = root.id.split("_")
            assert len(parts) == 3, f"节点ID格式错误: {root.id}"
            # 第一部分是宫名
            assert parts[0] in [p.display_name for p in Palace]
            # 第二部分是四化
            assert parts[1] in ["禄", "权", "科", "忌"]
            # 第三部分是深度数字
            assert parts[2].isdigit()

    def test_root_depth_is_zero(self) -> None:
        """测试根节点深度为0。"""
        chart = _make_chart_with_hua()
        builder = ProofTreeBuilder(SchoolContext.ZHONGZHOU)
        roots = builder.build(chart)
        for root in roots:
            assert root.id.endswith("_0"), f"根节点深度应为0: {root.id}"


class TestProofTreeSerialization:
    """证明树序列化测试。"""

    def test_to_dict(self) -> None:
        """测试ProofTreeNode.to_dict序列化。"""
        chart = _make_chart_with_hua()
        builder = ProofTreeBuilder(SchoolContext.ZHONGZHOU)
        roots = builder.build(chart)
        for root in roots:
            d = root.to_dict()
            assert "id" in d
            assert "source" in d
            assert "hua" in d
            assert "target" in d
            assert "valid" in d
            assert "children" in d
            assert "stepOffset" in d
            assert "validationDetail" in d

    def test_find_by_id(self) -> None:
        """测试在证明树中查找节点。"""
        chart = _make_chart_with_hua()
        builder = ProofTreeBuilder(SchoolContext.ZHONGZHOU)
        roots = builder.build(chart)
        if roots:
            target_id = roots[0].id
            found = roots[0].find_by_id(target_id)
            assert found is not None
            assert found.id == target_id

    def test_find_nonexistent_id(self) -> None:
        """测试查找不存在的节点ID。"""
        chart = _make_chart_with_hua()
        builder = ProofTreeBuilder(SchoolContext.ZHONGZHOU)
        roots = builder.build(chart)
        if roots:
            found = roots[0].find_by_id("nonexistent_id")
            assert found is None
