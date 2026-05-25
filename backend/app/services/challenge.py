"""质疑服务 - ChallengeService.

实现质疑回溯功能，定位证明树节点并回溯验证路径。
"""

from typing import List, Optional, Dict, Any

from app.models.enums import SchoolContext
from app.models.chart import Chart
from app.models.proof_tree import ProofTreeNode
from app.services.proof_tree import ProofTreeBuilder


class ChallengeService:
    """质疑服务，定位节点并回溯验证。"""

    def __init__(self, school: SchoolContext = SchoolContext.ZHONGZHOU) -> None:
        """初始化质疑服务。

        Args:
            school: 流派上下文
        """
        self._school = school
        self._builder = ProofTreeBuilder(school)

    def challenge(
        self, chart: Chart, node_id: str
    ) -> Dict[str, Any]:
        """质疑指定节点，回溯验证其合法性。

        Args:
            chart: 命盘数据
            node_id: 要质疑的证明树节点ID

        Returns:
            Dict: 包含节点信息、回溯路径和验证结果
        """
        # 构建证明树
        roots = self._builder.build(chart)

        # 在所有树中查找目标节点
        target_node: Optional[ProofTreeNode] = None
        for root in roots:
            found = root.find_by_id(node_id)
            if found is not None:
                target_node = found
                break

        if target_node is None:
            return {
                "found": False,
                "nodeId": node_id,
                "message": f"未找到节点 {node_id}",
            }

        # 回溯收集路径
        path = self.backtrack(roots, node_id)

        return {
            "found": True,
            "nodeId": node_id,
            "node": target_node.to_dict(),
            "path": [n.to_dict() for n in path],
            "pathLength": len(path),
            "valid": target_node.valid,
            "validationDetail": target_node.validation_detail.to_dict(),
        }

    @staticmethod
    def backtrack(
        roots: List[ProofTreeNode], node_id: str
    ) -> List[ProofTreeNode]:
        """收集从根到目标节点的路径。

        Args:
            roots: 证明树根节点列表
            node_id: 目标节点ID

        Returns:
            List[ProofTreeNode]: 从根到目标的路径
        """
        for root in roots:
            path = root.collect_path_to(node_id)
            if path is not None:
                return path
        return []
