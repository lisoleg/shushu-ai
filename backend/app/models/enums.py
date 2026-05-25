"""Enumerations for ShuShu AI domain models."""

from enum import Enum


class Palace(Enum):
    """十二宫位枚举，索引0-11，支持模12运算。"""

    MING = 0        # 命宫
    XIONGDI = 1     # 兄弟宫
    FUCI = 2        # 夫妻宫
    ZINV = 3        # 子女宫
    CAIBO = 4       # 财帛宫
    JIE = 5         # 疾厄宫
    QIANYI = 6      # 迁移宫
    JIAOYOU = 7     # 交友宫
    GUANLU = 8      # 官禄宫
    TIANZHAI = 9    # 田宅宫
    FUDE = 10       # 福德宫
    FUMU = 11       # 父母宫

    @property
    def display_name(self) -> str:
        """获取宫位的中文显示名。"""
        _NAMES = {
            0: "命宫", 1: "兄弟宫", 2: "夫妻宫", 3: "子女宫",
            4: "财帛宫", 5: "疾厄宫", 6: "迁移宫", 7: "交友宫",
            8: "官禄宫", 9: "田宅宫", 10: "福德宫", 11: "父母宫",
        }
        return _NAMES[self.value]

    def step(self, offset: int) -> "Palace":
        """从当前宫位步进offset宫，支持模12运算。"""
        return Palace((self.value + offset) % 12)


class Star(Enum):
    """星曜枚举，包含十四正曜及辅曜。"""

    # 紫微系六星
    ZIWEI = "紫微"
    TIANJI = "天机"
    TAIYANG = "太阳"
    WUQU = "武曲"
    TIANTONG = "天同"
    LIANZHEN = "廉贞"
    # 天府系八星
    TIANFU = "天府"
    TAIYIN = "太阴"
    TANLANG = "贪狼"
    JUMEN = "巨门"
    TIANXIANG = "天相"
    TIANLIANG = "天梁"
    QISHA = "七杀"
    POJUN = "破军"
    # 辅曜
    ZUOFU = "左辅"
    YOUBI = "右弼"
    WENCHANG = "文昌"
    WENQU = "文曲"
    LUCUN = "禄存"
    QINGYANG = "擎羊"
    TUOLUO = "陀罗"
    TIANKUI = "天魁"
    TIANYUE = "天钺"
    DIKONG = "地空"
    DIJIE = "地劫"
    HUOXING = "火星"
    LINGXING = "铃星"


class Hua(Enum):
    """四化枚举。"""

    LU = "禄"    # 化禄
    QUAN = "权"  # 化权
    KE = "科"    # 化科
    JI = "忌"    # 化忌


class Tiangan(Enum):
    """天干枚举。"""

    JIA = "甲"
    YI = "乙"
    BING = "丙"
    DING = "丁"
    WU = "戊"
    JI = "己"
    GENG = "庚"
    XIN = "辛"
    REN = "壬"
    GUI = "癸"

    @property
    def index(self) -> int:
        """获取天干的数字索引(0-9)。"""
        _IDX = {"甲": 0, "乙": 1, "丙": 2, "丁": 3, "戊": 4,
                "己": 5, "庚": 6, "辛": 7, "壬": 8, "癸": 9}
        return _IDX[self.value]


class Dizhi(Enum):
    """地支枚举。"""

    ZI = "子"
    CHOU = "丑"
    YIN = "寅"
    MAO = "卯"
    CHEN = "辰"
    SI = "巳"
    WU = "午"
    WEI = "未"
    SHEN = "申"
    YOU = "酉"
    XU = "戌"
    HAI = "亥"

    @property
    def index(self) -> int:
        """获取地支的数字索引(0-11)。"""
        _IDX = {"子": 0, "丑": 1, "寅": 2, "卯": 3, "辰": 4, "巳": 5,
                "午": 6, "未": 7, "申": 8, "酉": 9, "戌": 10, "亥": 11}
        return _IDX[self.value]


class SchoolContext(Enum):
    """流派枚举，不同流派可以有不同的飞宫步长规则。"""

    ZHONGZHOU = "中州派"
    FEIXING = "飞星派"
    HUIMIN = "惠民派"
