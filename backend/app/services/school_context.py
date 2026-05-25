"""流派上下文管理 - SchoolContextManager.

管理不同流派的配置，提供流派查询和对比功能。
"""

from typing import Dict, List, Any

from app.models.enums import Hua, SchoolContext
from app.services.fly_operator import SCHOOL_STEP_RULES, DEFAULT_STEP_RULES


class SchoolContextManager:
    """流派上下文管理器。"""

    @staticmethod
    def get_step_rules(school: SchoolContext) -> Dict[Hua, int]:
        """获取指定流派的步长规则。

        Args:
            school: 流派枚举

        Returns:
            Dict[Hua, int]: 四化类型到步长的映射
        """
        return SCHOOL_STEP_RULES.get(school, DEFAULT_STEP_RULES).copy()

    @staticmethod
    def get_school_names() -> List[str]:
        """获取所有流派名称列表。"""
        return [s.value for s in SchoolContext]

    @staticmethod
    def compare(schools: List[SchoolContext]) -> Dict[str, Any]:
        """对比多个流派的步长规则差异。

        Args:
            schools: 要对比的流派列表

        Returns:
            Dict: 对比结果，包含各流派的步长规则和差异点
        """
        result: Dict[str, Any] = {"schools": {}, "differences": []}

        for school in schools:
            rules = SchoolContextManager.get_step_rules(school)
            result["schools"][school.value] = {
                h.value: offset for h, offset in rules.items()
            }

        # 找出差异
        if len(schools) >= 2:
            for hua in Hua:
                offsets = []
                for school in schools:
                    rules = SchoolContextManager.get_step_rules(school)
                    offsets.append(rules.get(hua, 0))
                if len(set(offsets)) > 1:
                    diff_detail = {
                        "hua": hua.value,
                        "details": {},
                    }
                    for school in schools:
                        rules = SchoolContextManager.get_step_rules(school)
                        diff_detail["details"][school.value] = rules.get(hua, 0)
                    result["differences"].append(diff_detail)

        return result
