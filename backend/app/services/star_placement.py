"""安星服务 - StarPlacementService.

实现紫微斗数安星算法，根据出生信息生成命盘。
"""

from typing import Dict, List, Optional

from app.models.enums import Palace, Tiangan, Dizhi, Hua, SchoolContext
from app.models.palace_content import PalaceContent, FlyingHuaRecord
from app.models.chart import Chart
from app.services.born_hua import BornHuaService


# 紫微系星曜相对紫微的偏移（逆时针=负方向，地支递减）
ZIWEI_OFFSETS: Dict[str, int] = {
    "紫微": 0,
    "天机": -1,
    "太阳": -3,
    "武曲": -4,
    "天同": -5,
    "廉贞": -9,
}

# 天府系星曜相对天府的偏移（顺时针=正方向，地支递增）
TIANFU_OFFSETS: Dict[str, int] = {
    "天府": 0,
    "太阴": 1,
    "贪狼": 2,
    "巨门": 3,
    "天相": 4,
    "天梁": 5,
    "七杀": 6,
    "破军": 10,
}

# 五虎遁：年干 → 寅宫天干索引
WU_HU_DUN: Dict[int, int] = {
    0: 2,  # 甲 → 丙
    1: 4,  # 乙 → 戊
    2: 6,  # 丙 → 庚
    3: 8,  # 丁 → 壬
    4: 0,  # 戊 → 甲
    5: 2,  # 己 → 丙
    6: 4,  # 庚 → 戊
    7: 6,  # 辛 → 庚
    8: 8,  # 壬 → 壬
    9: 0,  # 癸 → 甲
}

# 纳音五行局：jiazi_idx // 2 → 局数
NAYIN_JUX: List[int] = [
    4, 6, 3, 5, 4, 6, 2, 5, 4, 3,
    2, 5, 6, 3, 2, 4, 6, 3, 5, 4,
    6, 2, 5, 4, 3, 2, 4, 6, 3, 2,
]

# 禄存地支按年干
LUCUN_DIZHI: Dict[int, int] = {
    0: 2,   # 甲 → 寅
    1: 3,   # 乙 → 卯
    2: 5,   # 丙 → 巳
    3: 6,   # 丁 → 午
    4: 5,   # 戊 → 巳
    5: 6,   # 己 → 午
    6: 8,   # 庚 → 申
    7: 9,   # 辛 → 酉
    8: 11,  # 壬 → 亥
    9: 0,   # 癸 → 子
}

# 天干名称列表（按索引）
TIANGAN_NAMES: List[str] = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]

# 地支名称列表（按索引）
DIZHI_NAMES: List[str] = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]


class StarPlacementService:
    """紫微斗数安星服务。"""

    @staticmethod
    def generate_chart(
        birth_year: int,
        birth_month: int,
        birth_day: int,
        birth_hour: int,
        school: SchoolContext = SchoolContext.ZHONGZHOU,
    ) -> Chart:
        """根据出生信息生成命盘。

        Args:
            birth_year: 出生年（公历）
            birth_month: 出生月（1-12，公历）
            birth_day: 出生日（1-31）
            birth_hour: 出生时（0-23，24小时制）
            school: 流派

        Returns:
            Chart: 生成的命盘
        """
        # 1. 计算年干
        year_tiangan_idx = (birth_year - 4) % 10
        born_tiangan = Tiangan(TIANGAN_NAMES[year_tiangan_idx])

        # 2. 计算时辰（0-11，子-亥）
        shichen = ((birth_hour + 1) // 2) % 12

        # 3. 计算命宫地支
        # 简化处理：使用输入月份作为农历月（实际应做公历转农历）
        lunar_month = birth_month
        ming_dizhi = (2 + (lunar_month - 1) - shichen + 120) % 12

        # 4. 分配各宫天干（五虎遁）
        yin_tiangan_idx = WU_HU_DUN[year_tiangan_idx]
        palace_tiangan = StarPlacementService._assign_tiangan(ming_dizhi, yin_tiangan_idx)

        # 5. 计算五行局
        jux = StarPlacementService._calc_wuxing_jux(ming_dizhi, palace_tiangan)

        # 6. 计算紫微地支位置
        ziwei_dizhi = StarPlacementService._calc_ziwei_dizhi(jux, birth_day)

        # 7. 计算天府地支位置
        tianfu_dizhi = (4 - ziwei_dizhi + 12) % 12

        # 8. 安十四正曜
        star_map: Dict[int, List[str]] = {}
        StarPlacementService._place_ziwei_series(star_map, ziwei_dizhi)
        StarPlacementService._place_tianfu_series(star_map, tianfu_dizhi)

        # 9. 安辅曜
        StarPlacementService._place_auxiliary_stars(
            star_map, year_tiangan_idx, lunar_month, shichen
        )

        # 10. 将地支位置映射到宫位索引，构建PalaceContent
        palaces: Dict[Palace, PalaceContent] = {}
        for palace in Palace:
            # 宫位i对应地支 = (ming_dizhi - i + 120) % 12
            dizhi = (ming_dizhi - palace.value + 120) % 12
            stars = star_map.get(dizhi, [])
            tiangan_val = palace_tiangan.get(palace)
            palaces[palace] = PalaceContent(
                mainStars=stars,
                tiangan=tiangan_val,
            )

        # 11. 安生年四化
        StarPlacementService._apply_born_hua(palaces, born_tiangan)

        return Chart(
            palaces=palaces,
            school=school,
            bornTiangan=born_tiangan,
            ming_dizhi=ming_dizhi,
        )

    @staticmethod
    def _assign_tiangan(
        ming_dizhi: int, yin_tiangan_idx: int
    ) -> Dict[Palace, Tiangan]:
        """根据命宫地支和五虎遁分配各宫天干。"""
        result: Dict[Palace, Tiangan] = {}
        for palace in Palace:
            # 宫位i对应的地支
            dizhi = (ming_dizhi - palace.value + 120) % 12
            # 地支d对应的天干索引
            tg_idx = (yin_tiangan_idx + (dizhi - 2 + 12) % 12) % 10
            result[palace] = Tiangan(TIANGAN_NAMES[tg_idx])
        return result

    @staticmethod
    def _calc_wuxing_jux(
        ming_dizhi: int, palace_tiangan: Dict[Palace, Tiangan]
    ) -> int:
        """计算五行局数。"""
        ming_tg_idx = palace_tiangan[Palace.MING].index
        # 甲子编号 = (6 * 天干idx - 5 * 地支idx) % 60
        jiazi_idx = (6 * ming_tg_idx - 5 * ming_dizhi + 600) % 60
        pair_idx = jiazi_idx // 2
        if pair_idx < len(NAYIN_JUX):
            return NAYIN_JUX[pair_idx]
        return 5  # 默认土五局

    @staticmethod
    def _calc_ziwei_dizhi(jux: int, day: int) -> int:
        """计算紫微星地支位置。"""
        import math
        offset = math.ceil(day / jux) - 1
        return (2 + offset) % 12  # 从寅(2)起

    @staticmethod
    def _place_ziwei_series(
        star_map: Dict[int, List[str]], ziwei_dizhi: int
    ) -> None:
        """安紫微系六星。"""
        for star_name, offset in ZIWEI_OFFSETS.items():
            dizhi = (ziwei_dizhi + offset + 120) % 12
            if dizhi not in star_map:
                star_map[dizhi] = []
            star_map[dizhi].append(star_name)

    @staticmethod
    def _place_tianfu_series(
        star_map: Dict[int, List[str]], tianfu_dizhi: int
    ) -> None:
        """安天府系八星。"""
        for star_name, offset in TIANFU_OFFSETS.items():
            dizhi = (tianfu_dizhi + offset) % 12
            if dizhi not in star_map:
                star_map[dizhi] = []
            star_map[dizhi].append(star_name)

    @staticmethod
    def _place_auxiliary_stars(
        star_map: Dict[int, List[str]],
        year_tiangan_idx: int,
        month: int,
        shichen: int,
    ) -> None:
        """安辅曜。"""
        # 左辅：正月从辰起顺行
        zuofu_dizhi = (4 + month - 1) % 12
        star_map.setdefault(zuofu_dizhi, []).append("左辅")

        # 右弼：正月从戌起逆行
        youbi_dizhi = (10 - month + 1 + 120) % 12
        star_map.setdefault(youbi_dizhi, []).append("右弼")

        # 文昌：从戌起逆数至生时
        wenchang_dizhi = (10 - shichen + 120) % 12
        star_map.setdefault(wenchang_dizhi, []).append("文昌")

        # 文曲：从辰起顺数至生时
        wenqu_dizhi = (4 + shichen) % 12
        star_map.setdefault(wenqu_dizhi, []).append("文曲")

        # 禄存
        lucun_dizhi = LUCUN_DIZHI[year_tiangan_idx]
        star_map.setdefault(lucun_dizhi, []).append("禄存")

        # 擎羊：禄存顺行1宫
        qingyang_dizhi = (lucun_dizhi + 1) % 12
        star_map.setdefault(qingyang_dizhi, []).append("擎羊")

        # 陀罗：禄存逆行1宫
        tuoluo_dizhi = (lucun_dizhi - 1 + 12) % 12
        star_map.setdefault(tuoluo_dizhi, []).append("陀罗")

    @staticmethod
    def _apply_born_hua(
        palaces: Dict[Palace, PalaceContent], born_tiangan: Tiangan
    ) -> None:
        """将生年四化应用到命盘各宫。"""
        born_hua = BornHuaService.get_born_hua(born_tiangan)

        # 建立星曜到宫位的映射
        star_to_palace: Dict[str, Palace] = {}
        for palace, pc in palaces.items():
            for star in pc.mainStars:
                star_to_palace[star] = palace

        # 将四化标记添加到对应宫位
        for hua, star_name in born_hua.items():
            target_palace = star_to_palace.get(star_name)
            if target_palace is not None:
                pc = palaces[target_palace]
                if hua not in pc.selfHua:
                    pc.selfHua.append(hua)
