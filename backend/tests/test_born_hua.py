"""生年四化服务测试。"""

import pytest
from app.models.enums import Hua, Tiangan
from app.services.born_hua import BornHuaService, BORN_HUA_TABLE


class TestBornHuaService:
    """BornHuaService测试。"""

    def test_get_born_hua_jia(self) -> None:
        """测试甲干四化。"""
        result = BornHuaService.get_born_hua(Tiangan.JIA)
        assert result[Hua.LU] == "廉贞"
        assert result[Hua.QUAN] == "破军"
        assert result[Hua.KE] == "武曲"
        assert result[Hua.JI] == "太阳"

    def test_get_born_hua_yi(self) -> None:
        """测试乙干四化。"""
        result = BornHuaService.get_born_hua(Tiangan.YI)
        assert result[Hua.LU] == "天机"
        assert result[Hua.QUAN] == "天梁"
        assert result[Hua.KE] == "紫微"
        assert result[Hua.JI] == "太阴"

    def test_get_born_hua_ding(self) -> None:
        """测试丁干四化（必须包含巨门）。"""
        result = BornHuaService.get_born_hua(Tiangan.DING)
        assert result[Hua.LU] == "太阴"
        assert result[Hua.QUAN] == "天同"
        assert result[Hua.KE] == "天机"
        assert result[Hua.JI] == "巨门"

    def test_get_born_hua_all_tiangan(self) -> None:
        """测试所有天干都有完整的四化。"""
        for tg in Tiangan:
            result = BornHuaService.get_born_hua(tg)
            assert len(result) == 4
            assert Hua.LU in result
            assert Hua.QUAN in result
            assert Hua.KE in result
            assert Hua.JI in result

    def test_get_hua_star(self) -> None:
        """测试获取单个四化星曜。"""
        star = BornHuaService.get_hua_star(Tiangan.JIA, Hua.LU)
        assert star == "廉贞"

    def test_get_all_born_hua(self) -> None:
        """测试获取完整四化表。"""
        table = BornHuaService.get_all_born_hua()
        assert len(table) == 10
        assert "甲" in table
        assert "癸" in table

    def test_born_hua_table_completeness(self) -> None:
        """测试生年四化表的完整性（每干四化齐全）。"""
        for tg, hua_map in BORN_HUA_TABLE.items():
            assert "禄" in hua_map, f"{tg}缺少化禄"
            assert "权" in hua_map, f"{tg}缺少化权"
            assert "科" in hua_map, f"{tg}缺少化科"
            assert "忌" in hua_map, f"{tg}缺少化忌"
