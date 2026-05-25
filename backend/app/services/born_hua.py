"""生年四化服务 - BornHuaService.

提供生年四化表查询功能。
"""

from typing import Dict

from app.models.enums import Hua, Tiangan

# 生年四化表：天干 → {四化类型 → 星曜名}
BORN_HUA_TABLE: Dict[str, Dict[str, str]] = {
    "甲": {"禄": "廉贞", "权": "破军", "科": "武曲", "忌": "太阳"},
    "乙": {"禄": "天机", "权": "天梁", "科": "紫微", "忌": "太阴"},
    "丙": {"禄": "天同", "权": "天机", "科": "文昌", "忌": "廉贞"},
    "丁": {"禄": "太阴", "权": "天同", "科": "天机", "忌": "巨门"},
    "戊": {"禄": "贪狼", "权": "太阴", "科": "右弼", "忌": "天机"},
    "己": {"禄": "武曲", "权": "贪狼", "科": "天梁", "忌": "文曲"},
    "庚": {"禄": "太阳", "权": "武曲", "科": "太阴", "忌": "天同"},
    "辛": {"禄": "巨门", "权": "太阳", "科": "文曲", "忌": "文昌"},
    "壬": {"禄": "天梁", "权": "紫微", "科": "左辅", "忌": "武曲"},
    "癸": {"禄": "破军", "权": "巨门", "科": "太阴", "忌": "贪狼"},
}


class BornHuaService:
    """生年四化查询服务。"""

    @staticmethod
    def get_born_hua(tiangan: Tiangan) -> Dict[Hua, str]:
        """根据天干获取生年四化映射。

        Args:
            tiangan: 天干枚举值

        Returns:
            Dict[Hua, str]: 四化类型到星曜名的映射
        """
        tg_value = tiangan.value
        if tg_value not in BORN_HUA_TABLE:
            raise ValueError(f"天干 '{tg_value}' 不在生年四化表中")
        raw = BORN_HUA_TABLE[tg_value]
        return {Hua(k): v for k, v in raw.items()}

    @staticmethod
    def get_hua_star(tiangan: Tiangan, hua: Hua) -> str:
        """根据天干和四化类型获取对应星曜。

        Args:
            tiangan: 天干枚举值
            hua: 四化类型

        Returns:
            str: 星曜名称
        """
        born_hua = BornHuaService.get_born_hua(tiangan)
        if hua not in born_hua:
            raise ValueError(f"天干 '{tiangan.value}' 的 {hua.value} 化不存在")
        return born_hua[hua]

    @staticmethod
    def get_all_born_hua() -> Dict[str, Dict[str, str]]:
        """获取完整的生年四化表。"""
        return BORN_HUA_TABLE.copy()
