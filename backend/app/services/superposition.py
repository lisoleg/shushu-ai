"""非结合叠加算子 - SuperpositionOperator.

实现 ⊕ 算子，叠加两个宫位内容。
注意：该算子不满足结合律。
"""

from app.models.palace_content import PalaceContent


class SuperpositionOperator:
    """非结合叠加算子，实现 ⊕ 操作。"""

    @staticmethod
    def superpose(pc1: PalaceContent, pc2: PalaceContent) -> PalaceContent:
        """执行 ⊕ 叠加操作。

        规则：
        - mainStars: 列表拼接
        - selfHua: pc1优先，pc1为空时取pc2
        - flyingHua: 列表追加，保留顺序

        注意：该算子不满足结合律，即 (A ⊕ B) ⊕ C ≠ A ⊕ (B ⊕ C)

        Args:
            pc1: 第一个宫位内容
            pc2: 第二个宫位内容

        Returns:
            PalaceContent: 叠加后的宫位内容
        """
        return PalaceContent(
            mainStars=pc1.mainStars + pc2.mainStars,
            selfHua=pc1.selfHua if pc1.selfHua else pc2.selfHua,
            flyingHua=pc1.flyingHua + pc2.flyingHua,
            tiangan=pc1.tiangan if pc1.tiangan else pc2.tiangan,
        )
