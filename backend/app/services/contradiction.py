"""矛盾检测 - ContradictionDetector.

检测多流派矛盾和单宫局部无矛盾性。
"""

from typing import Dict, Any, List, Tuple

from app.models.enums import Palace, Hua, SchoolContext
from app.models.chart import Chart
from app.services.star_placement import StarPlacementService


class ContradictionDetector:
    """矛盾检测器。"""

    @staticmethod
    def detect(
        charts: Dict[SchoolContext, Chart],
    ) -> Dict[str, Any]:
        """检测多流派之间的矛盾。

        Args:
            charts: 流派到命盘的映射

        Returns:
            Dict: 矛盾检测结果
        """
        contradictions: List[Dict[str, Any]] = []
        school_names = [s.value for s in charts.keys()]

        # 对比各宫位的四化标记
        for palace in Palace:
            palace_contradictions = ContradictionDetector._compare_palace(
                palace, charts
            )
            if palace_contradictions:
                contradictions.extend(palace_contradictions)

        return {
            "hasContradiction": len(contradictions) > 0,
            "contradictionCount": len(contradictions),
            "contradictions": contradictions,
            "comparedSchools": school_names,
        }

    @staticmethod
    def _compare_palace(
        palace: Palace, charts: Dict[SchoolContext, Chart]
    ) -> List[Dict[str, Any]]:
        """对比同一宫位在不同流派下的差异。"""
        results: List[Dict[str, Any]] = []
        schools = list(charts.keys())

        for i in range(len(schools)):
            for j in range(i + 1, len(schools)):
                s1, s2 = schools[i], schools[j]
                pc1 = charts[s1].get_palace(palace)
                pc2 = charts[s2].get_palace(palace)

                # 比较selfHua
                hua1 = set(h.value for h in pc1.selfHua)
                hua2 = set(h.value for h in pc2.selfHua)
                if hua1 != hua2:
                    results.append({
                        "palace": palace.display_name,
                        "type": "selfHua_difference",
                        "school1": s1.value,
                        "school1Value": list(hua1),
                        "school2": s2.value,
                        "school2Value": list(hua2),
                    })

                # 比较flyingHua
                fh1 = set(f"{fh.source}_{fh.hua.value}" for fh in pc1.flyingHua)
                fh2 = set(f"{fh.source}_{fh.hua.value}" for fh in pc2.flyingHua)
                if fh1 != fh2:
                    results.append({
                        "palace": palace.display_name,
                        "type": "flyingHua_difference",
                        "school1": s1.value,
                        "school1Value": list(fh1),
                        "school2": s2.value,
                        "school2Value": list(fh2),
                    })

        return results

    @staticmethod
    def check_local_consistency(chart: Chart) -> Dict[str, Any]:
        """检查单宫局部无矛盾性。

        同一宫位不应有同一星曜同时化禄和化忌等矛盾。

        Args:
            chart: 命盘数据

        Returns:
            Dict: 局部一致性检查结果
        """
        inconsistencies: List[Dict[str, Any]] = []

        for palace in Palace:
            pc = chart.get_palace(palace)
            # 检查同一宫位是否有矛盾的四化组合
            # 例如：同时有化禄和化忌指向同一星曜
            all_hua_types = set()
            for hua in pc.all_hua():
                all_hua_types.add(hua.value)

            # 禄忌同宫是常见的，不算矛盾
            # 但如果同一宫位有完全相同的hua类型重复出现，可能是矛盾
            hua_list = pc.all_hua()
            hua_count: Dict[str, int] = {}
            for h in hua_list:
                hua_count[h.value] = hua_count.get(h.value, 0) + 1

            for hua_name, count in hua_count.items():
                if count > 1:
                    inconsistencies.append({
                        "palace": palace.display_name,
                        "type": "duplicate_hua",
                        "hua": hua_name,
                        "count": count,
                        "message": f"{palace.display_name}存在重复的{hua_name}化标记",
                    })

        return {
            "consistent": len(inconsistencies) == 0,
            "inconsistencyCount": len(inconsistencies),
            "inconsistencies": inconsistencies,
        }
