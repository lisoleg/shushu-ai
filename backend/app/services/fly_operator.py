"""飞宫算子 - FlyOperator.

实现飞宫操作，根据四化类型和流派步长规则计算目标宫位。
"""

from typing import Dict

from app.models.enums import Palace, Hua, SchoolContext

# 默认步长规则：中州派
DEFAULT_STEP_RULES: Dict[Hua, int] = {
    Hua.LU: 1,     # 化禄：顺行1宫
    Hua.QUAN: 3,   # 化权：顺行3宫
    Hua.KE: 6,     # 化科：顺行6宫
    Hua.JI: -2,    # 化忌：逆行2宫
}

# 各流派的步长规则
SCHOOL_STEP_RULES: Dict[SchoolContext, Dict[Hua, int]] = {
    SchoolContext.ZHONGZHOU: {
        Hua.LU: 1,
        Hua.QUAN: 3,
        Hua.KE: 6,
        Hua.JI: -2,
    },
    SchoolContext.FEIXING: {
        Hua.LU: 1,
        Hua.QUAN: 2,
        Hua.KE: 4,
        Hua.JI: -1,
    },
    SchoolContext.HUIMIN: {
        Hua.LU: 2,
        Hua.QUAN: 4,
        Hua.KE: 8,
        Hua.JI: -3,
    },
}


class FlyOperator:
    """飞宫算子，根据步长规则计算飞宫目标。"""

    def __init__(self, school: SchoolContext = SchoolContext.ZHONGZHOU) -> None:
        """初始化飞宫算子。

        Args:
            school: 流派上下文，决定步长规则
        """
        self.school = school
        self._step_rules: Dict[Hua, int] = SCHOOL_STEP_RULES.get(
            school, DEFAULT_STEP_RULES
        )

    def fly(self, source: Palace, hua: Hua) -> Palace:
        """执行飞宫操作。

        从源宫位出发，根据四化类型的步长规则计算目标宫位。

        Args:
            source: 源宫位
            hua: 四化类型

        Returns:
            Palace: 目标宫位
        """
        step_offset = self.step(hua)
        return source.step(step_offset)

    def step(self, hua: Hua) -> int:
        """获取指定四化类型的步长。

        Args:
            hua: 四化类型

        Returns:
            int: 步长偏移量（正为顺行，负为逆行）
        """
        return self._step_rules.get(hua, DEFAULT_STEP_RULES[hua])

    @property
    def step_rules(self) -> Dict[Hua, int]:
        """获取当前流派的步长规则。"""
        return self._step_rules.copy()
