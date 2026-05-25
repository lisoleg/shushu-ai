"""飞宫证明树构建 - ProofTreeBuilder.

从Chart生成完整证明树，递归构建飞宫验证链。
"""

from typing import List, Set, Optional

from app.models.enums import Palace, Hua, SchoolContext
from app.models.chart import Chart
from app.models.proof_tree import ProofTreeNode, ValidationDetail
from app.services.fly_operator import FlyOperator
from app.services.valid_fly import ValidFlyChecker


MAX_DEPTH = 12  # 最大递归深度


class ProofTreeBuilder:
    """飞宫证明树构建器。"""

    def __init__(self, school: SchoolContext = SchoolContext.ZHONGZHOU) -> None:
        """初始化构建器。

        Args:
            school: 流派上下文
        """
        self._school = school
        self._fly_op = FlyOperator(school)
        self._checker = ValidFlyChecker(self._fly_op)

    def build(self, chart: Chart) -> List[ProofTreeNode]:
        """从命盘生成完整证明树。

        对每个含四化标记的宫位，执行飞宫操作，递归构建证明树。

        Args:
            chart: 命盘数据

        Returns:
            List[ProofTreeNode]: 证明树根节点列表
        """
        roots: List[ProofTreeNode] = []
        for palace in Palace:
            pc = chart.get_palace(palace)
            all_hua = pc.all_hua()
            for hua in all_hua:
                visited: Set[str] = set()
                node = self._recursive_build(
                    chart, palace, hua, depth=0, visited=visited
                )
                if node is not None:
                    roots.append(node)
        return roots

    def _recursive_build(
        self,
        chart: Chart,
        source: Palace,
        hua: Hua,
        depth: int,
        visited: Set[str],
    ) -> Optional[ProofTreeNode]:
        """递归构建证明树。

        Args:
            chart: 命盘
            source: 源宫位
            hua: 四化类型
            depth: 当前深度
            visited: 已访问的节点ID集合（用于检测环路）

        Returns:
            Optional[ProofTreeNode]: 证明树节点，深度超限或环路则返回None
        """
        # 深度限制
        if depth >= MAX_DEPTH:
            return None

        # 生成节点ID
        node_id = f"{source.display_name}_{hua.value}_{depth}"

        # 环路检测
        if node_id in visited:
            return None
        visited.add(node_id)

        # 执行飞宫
        target = self._fly_op.fly(source, hua)
        step_offset = self._fly_op.step(hua)

        # ValidFly验证
        vf_result = self._checker.check(chart, source, hua, target)
        validation_detail = ValidationDetail(
            source_has_hua=vf_result.source_has_hua,
            target_neq_source=vf_result.target_neq_source,
            step_matches=vf_result.step_matches,
        )

        # 递归构建子节点：对目标宫位的所有四化继续飞宫
        children: List[ProofTreeNode] = []
        if vf_result.valid:
            target_pc = chart.get_palace(target)
            for child_hua in target_pc.all_hua():
                child_visited = set(visited)
                child_node = self._recursive_build(
                    chart, target, child_hua, depth + 1, child_visited
                )
                if child_node is not None:
                    children.append(child_node)

        return ProofTreeNode(
            id=node_id,
            source=source,
            hua=hua,
            target=target,
            valid=vf_result.valid,
            children=children,
            step_offset=step_offset,
            validation_detail=validation_detail,
        )
