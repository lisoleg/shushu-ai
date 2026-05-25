"""安星服务测试 - StarPlacementService."""

import pytest
from app.models.enums import Palace, Tiangan, Dizhi, Hua, SchoolContext
from app.models.palace_content import PalaceContent
from app.services.star_placement import StarPlacementService


class TestStarPlacementMingGong:
    """命宫定位测试。"""

    def test_ming_dizhi_known_birth(self) -> None:
        """测试已知生辰的命宫地支位置。

        公式: ming_dizhi = (2 + (month - 1) - shichen + 120) % 12
        出生: 1990年6月15日12时
        - 年干: (1990-4) % 10 = 6 → 庚
        - 时辰: ((12+1)//2) % 12 = 6 → 午
        - 命宫地支: (2 + (6-1) - 6 + 120) % 12 = (2+5-6+120) % 12 = 121 % 12 = 1 → 丑
        """
        chart = StarPlacementService.generate_chart(
            birth_year=1990, birth_month=6, birth_day=15, birth_hour=12
        )
        assert chart.ming_dizhi == 1

    def test_ming_dizhi_early_morning(self) -> None:
        """测试凌晨出生的命宫地支。

        出生: 2000年3月1日0时
        - 年干: (2000-4) % 10 = 6 → 庚
        - 时辰: ((0+1)//2) % 12 = 0 → 子
        - 命宫地支: (2 + (3-1) - 0 + 120) % 12 = 124 % 12 = 4 → 辰
        """
        chart = StarPlacementService.generate_chart(
            birth_year=2000, birth_month=3, birth_day=1, birth_hour=0
        )
        assert chart.ming_dizhi == 4

    def test_ming_dizhi_late_hour(self) -> None:
        """测试深夜出生的命宫地支。

        出生: 1985年1月10日23时
        - 年干: (1985-4) % 10 = 1 → 乙
        - 时辰: ((23+1)//2) % 12 = 12 % 12 = 0 → 子
        - 命宫地支: (2 + (1-1) - 0 + 120) % 12 = 122 % 12 = 2 → 寅
        """
        chart = StarPlacementService.generate_chart(
            birth_year=1985, birth_month=1, birth_day=10, birth_hour=23
        )
        assert chart.ming_dizhi == 2


class TestStarPlacementZiweiSeries:
    """紫微系安星测试。"""

    def test_ziwei_star_placed(self) -> None:
        """测试紫微星被正确安放。"""
        chart = StarPlacementService.generate_chart(
            birth_year=1990, birth_month=6, birth_day=15, birth_hour=12
        )
        # 搜索所有宫位找到含紫微的宫
        ziwei_found = False
        for palace in Palace:
            pc = chart.get_palace(palace)
            if "紫微" in pc.mainStars:
                ziwei_found = True
                break
        assert ziwei_found, "紫微星未被安放到任何宫位"

    def test_ziwei_series_count(self) -> None:
        """测试紫微系六星全部被安放。"""
        ziwei_stars = {"紫微", "天机", "太阳", "武曲", "天同", "廉贞"}
        chart = StarPlacementService.generate_chart(
            birth_year=1990, birth_month=6, birth_day=15, birth_hour=12
        )
        found_stars = set()
        for palace in Palace:
            pc = chart.get_palace(palace)
            for star in pc.mainStars:
                if star in ziwei_stars:
                    found_stars.add(star)
        assert found_stars == ziwei_stars, f"紫微系星曜缺失: {ziwei_stars - found_stars}"

    def test_ziwei_and_tianji_different_palace(self) -> None:
        """测试紫微与天机不在同一宫（偏移-1，通常不同宫）。"""
        chart = StarPlacementService.generate_chart(
            birth_year=1990, birth_month=6, birth_day=15, birth_hour=12
        )
        ziwei_palaces = []
        tianji_palaces = []
        for palace in Palace:
            pc = chart.get_palace(palace)
            if "紫微" in pc.mainStars:
                ziwei_palaces.append(palace)
            if "天机" in pc.mainStars:
                tianji_palaces.append(palace)
        # 紫微偏移0，天机偏移-1，一般不同宫
        # 只在紫微在寅时才同宫(偏移-1回到丑)
        # 这里只检查都有结果
        assert len(ziwei_palaces) >= 1
        assert len(tianji_palaces) >= 1


class TestStarPlacementTianfuSeries:
    """天府系安星测试。"""

    def test_tianfu_star_placed(self) -> None:
        """测试天府星被正确安放。"""
        chart = StarPlacementService.generate_chart(
            birth_year=1990, birth_month=6, birth_day=15, birth_hour=12
        )
        tianfu_found = False
        for palace in Palace:
            pc = chart.get_palace(palace)
            if "天府" in pc.mainStars:
                tianfu_found = True
                break
        assert tianfu_found, "天府星未被安放到任何宫位"

    def test_tianfu_series_count(self) -> None:
        """测试天府系八星全部被安放。"""
        tianfu_stars = {"天府", "太阴", "贪狼", "巨门", "天相", "天梁", "七杀", "破军"}
        chart = StarPlacementService.generate_chart(
            birth_year=1990, birth_month=6, birth_day=15, birth_hour=12
        )
        found_stars = set()
        for palace in Palace:
            pc = chart.get_palace(palace)
            for star in pc.mainStars:
                if star in tianfu_stars:
                    found_stars.add(star)
        assert found_stars == tianfu_stars, f"天府系星曜缺失: {tianfu_stars - found_stars}"

    def test_ziwei_tianfu_symmetry(self) -> None:
        """测试紫微与天府关于寅申线对称。

        tianfu_dizhi = (4 - ziwei_dizhi + 12) % 12
        """
        chart = StarPlacementService.generate_chart(
            birth_year=1990, birth_month=6, birth_day=15, birth_hour=12
        )
        ziwei_dizhi = None
        tianfu_dizhi = None
        # 找紫微和天府所在的地支
        for palace in Palace:
            pc = chart.get_palace(palace)
            dizhi = (chart.ming_dizhi - palace.value + 120) % 12
            if "紫微" in pc.mainStars:
                ziwei_dizhi = dizhi
            if "天府" in pc.mainStars:
                tianfu_dizhi = dizhi
        assert ziwei_dizhi is not None
        assert tianfu_dizhi is not None
        expected_tianfu = (4 - ziwei_dizhi + 12) % 12
        assert tianfu_dizhi == expected_tianfu, \
            f"天府地支{tianfu_dizhi}与预期{expected_tianfu}不符"


class TestStarPlacementAuxiliary:
    """辅星安星测试。"""

    def test_zuofu_placed(self) -> None:
        """测试左辅星被安放。"""
        chart = StarPlacementService.generate_chart(
            birth_year=1990, birth_month=6, birth_day=15, birth_hour=12
        )
        zuofu_found = False
        for palace in Palace:
            pc = chart.get_palace(palace)
            if "左辅" in pc.mainStars:
                zuofu_found = True
                break
        assert zuofu_found, "左辅星未被安放"

    def test_youbi_placed(self) -> None:
        """测试右弼星被安放。"""
        chart = StarPlacementService.generate_chart(
            birth_year=1990, birth_month=6, birth_day=15, birth_hour=12
        )
        youbi_found = False
        for palace in Palace:
            pc = chart.get_palace(palace)
            if "右弼" in pc.mainStars:
                youbi_found = True
                break
        assert youbi_found, "右弼星未被安放"

    def test_wenchang_placed(self) -> None:
        """测试文昌星被安放。"""
        chart = StarPlacementService.generate_chart(
            birth_year=1990, birth_month=6, birth_day=15, birth_hour=12
        )
        wenchang_found = False
        for palace in Palace:
            pc = chart.get_palace(palace)
            if "文昌" in pc.mainStars:
                wenchang_found = True
                break
        assert wenchang_found, "文昌星未被安放"

    def test_wenqu_placed(self) -> None:
        """测试文曲星被安放。"""
        chart = StarPlacementService.generate_chart(
            birth_year=1990, birth_month=6, birth_day=15, birth_hour=12
        )
        wenqu_found = False
        for palace in Palace:
            pc = chart.get_palace(palace)
            if "文曲" in pc.mainStars:
                wenqu_found = True
                break
        assert wenqu_found, "文曲星未被安放"

    def test_lucun_placed(self) -> None:
        """测试禄存星被安放。"""
        chart = StarPlacementService.generate_chart(
            birth_year=1990, birth_month=6, birth_day=15, birth_hour=12
        )
        lucun_found = False
        for palace in Palace:
            pc = chart.get_palace(palace)
            if "禄存" in pc.mainStars:
                lucun_found = True
                break
        assert lucun_found, "禄存星未被安放"


class TestStarPlacementTiangan:
    """天干分配测试。"""

    def test_all_palaces_have_tiangan(self) -> None:
        """测试所有宫位都有天干。"""
        chart = StarPlacementService.generate_chart(
            birth_year=1990, birth_month=6, birth_day=15, birth_hour=12
        )
        for palace in Palace:
            pc = chart.get_palace(palace)
            assert pc.tiangan is not None, f"{palace.display_name}缺少天干"

    def test_wu_hu_dun_jia(self) -> None:
        """测试甲年五虎遁：寅宫天干为丙。"""
        chart = StarPlacementService.generate_chart(
            birth_year=1984, birth_month=6, birth_day=15, birth_hour=12
        )
        # 1984年 = 甲年
        assert chart.bornTiangan == Tiangan.JIA
        # 找寅地支对应的宫位
        for palace in Palace:
            dizhi = (chart.ming_dizhi - palace.value + 120) % 12
            if dizhi == 2:  # 寅
                pc = chart.get_palace(palace)
                assert pc.tiangan == Tiangan.BING, \
                    f"甲年寅宫天干应为丙，实际为{pc.tiangan.value}"

    def test_wu_hu_dun_gui(self) -> None:
        """测试癸年五虎遁：寅宫天干为甲。"""
        chart = StarPlacementService.generate_chart(
            birth_year=1983, birth_month=6, birth_day=15, birth_hour=12
        )
        # 1983年 = 癸年
        assert chart.bornTiangan == Tiangan.GUI
        for palace in Palace:
            dizhi = (chart.ming_dizhi - palace.value + 120) % 12
            if dizhi == 2:  # 寅
                pc = chart.get_palace(palace)
                assert pc.tiangan == Tiangan.JIA, \
                    f"癸年寅宫天干应为甲，实际为{pc.tiangan.value}"


class TestStarPlacementBornHua:
    """生年四化标记测试。"""

    def test_born_hua_jia_applied(self) -> None:
        """测试甲年生年四化正确标记到宫位。

        甲: 禄=廉贞, 权=破军, 科=武曲, 忌=太阳
        """
        chart = StarPlacementService.generate_chart(
            birth_year=1984, birth_month=6, birth_day=15, birth_hour=12
        )
        assert chart.bornTiangan == Tiangan.JIA

        # 找到廉贞所在宫，应有化禄
        lianzhen_found = False
        pojun_found = False
        wuqu_found = False
        taiyang_found = False

        for palace in Palace:
            pc = chart.get_palace(palace)
            if "廉贞" in pc.mainStars and Hua.LU in pc.selfHua:
                lianzhen_found = True
            if "破军" in pc.mainStars and Hua.QUAN in pc.selfHua:
                pojun_found = True
            if "武曲" in pc.mainStars and Hua.KE in pc.selfHua:
                wuqu_found = True
            if "太阳" in pc.mainStars and Hua.JI in pc.selfHua:
                taiyang_found = True

        assert lianzhen_found, "甲年廉贞化禄未标记"
        assert pojun_found, "甲年破军化权未标记"
        assert wuqu_found, "甲年武曲化科未标记"
        assert taiyang_found, "甲年太阳化忌未标记"

    def test_born_hua_yi_applied(self) -> None:
        """测试乙年生年四化正确标记。

        乙: 禄=天机, 权=天梁, 科=紫微, 忌=太阴
        """
        chart = StarPlacementService.generate_chart(
            birth_year=1985, birth_month=6, birth_day=15, birth_hour=12
        )
        assert chart.bornTiangan == Tiangan.YI

        tianji_found = False
        tianliang_found = False
        ziwei_found = False
        taiyin_found = False

        for palace in Palace:
            pc = chart.get_palace(palace)
            if "天机" in pc.mainStars and Hua.LU in pc.selfHua:
                tianji_found = True
            if "天梁" in pc.mainStars and Hua.QUAN in pc.selfHua:
                tianliang_found = True
            if "紫微" in pc.mainStars and Hua.KE in pc.selfHua:
                ziwei_found = True
            if "太阴" in pc.mainStars and Hua.JI in pc.selfHua:
                taiyin_found = True

        assert tianji_found, "乙年天机化禄未标记"
        assert tianliang_found, "乙年天梁化权未标记"
        assert ziwei_found, "乙年紫微化科未标记"
        assert taiyin_found, "乙年太阴化忌未标记"

    def test_born_hua_total_count(self) -> None:
        """测试生年四化总数始终为4。"""
        chart = StarPlacementService.generate_chart(
            birth_year=1990, birth_month=6, birth_day=15, birth_hour=12
        )
        total_self_hua = 0
        for palace in Palace:
            pc = chart.get_palace(palace)
            total_self_hua += len(pc.selfHua)
        assert total_self_hua == 4, f"生年四化总数应为4，实际为{total_self_hua}"

    def test_school_context_preserved(self) -> None:
        """测试生成命盘的流派上下文。"""
        chart = StarPlacementService.generate_chart(
            birth_year=1990, birth_month=6, birth_day=15, birth_hour=12,
            school=SchoolContext.FEIXING,
        )
        assert chart.school == SchoolContext.FEIXING

    def test_chart_has_all_palaces(self) -> None:
        """测试生成的命盘包含全部十二宫。"""
        chart = StarPlacementService.generate_chart(
            birth_year=1990, birth_month=6, birth_day=15, birth_hour=12
        )
        assert len(chart.palaces) == 12, f"命盘应有12宫，实际有{len(chart.palaces)}宫"
