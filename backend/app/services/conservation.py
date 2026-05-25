"""四化守恒检验 - ConservationChecker.

验证四化守恒律：生年四化总数应与飞宫标记总数一致。
"""

from typing import Dict, Any, List

from app.models.enums import Palace, Hua
from app.models.chart import Chart


class ConservationChecker:
    """四化守恒检验器。"""

    @staticmethod
    def check(chart: Chart) -> Dict[str, Any]:
        """验证四化守恒律。

        生年四化产生4个化标记，飞宫操作每次也产生4个化标记。
        守恒律要求：所有宫位的selfHua + flyingHua总数应等于4的倍数，
        且生年四化总数始终为4。

        Args:
            chart: 命盘数据

        Returns:
            Dict: 守恒检查结果
        """
        # 统计生年四化总数（始终应为4）
        born_hua_count = 0
        for palace in Palace:
            pc = chart.get_palace(palace)
            born_hua_count += len(pc.selfHua)

        # 统计飞宫标记总数
        flying_hua_count = 0
        palace_details: List[Dict[str, Any]] = []
        for palace in Palace:
            pc = chart.get_palace(palace)
            count = len(pc.flyingHua)
            flying_hua_count += count
            if count > 0 or len(pc.selfHua) > 0:
                palace_details.append({
                    "palace": palace.display_name,
                    "selfHuaCount": len(pc.selfHua),
                    "flyingHuaCount": count,
                    "totalCount": len(pc.selfHua) + count,
                })

        total_hua = born_hua_count + flying_hua_count

        # 生年四化数应为4
        born_conserved = born_hua_count == 4

        # 总数应为4的倍数
        total_conserved = total_hua % 4 == 0

        # 各宫四化计数
        hua_by_type = ConservationChecker._count_hua_by_type(chart)

        return {
            "conserved": born_conserved and total_conserved,
            "bornHuaCount": born_hua_count,
            "flyingHuaCount": flying_hua_count,
            "totalHuaCount": total_hua,
            "bornConserved": born_conserved,
            "totalConserved": total_conserved,
            "huaByType": hua_by_type,
            "palaceDetails": palace_details,
        }

    @staticmethod
    def _count_hua_by_type(chart: Chart) -> Dict[str, int]:
        """统计各类型四化的数量。"""
        counts: Dict[str, int] = {h.value: 0 for h in Hua}
        for palace in Palace:
            pc = chart.get_palace(palace)
            for hua in pc.selfHua:
                counts[hua.value] += 1
            for fh in pc.flyingHua:
                counts[fh.hua.value] += 1
        return counts
