"""Chart dataclass - 命盘模型."""

from dataclasses import dataclass, field
from typing import Dict, Optional, Any

from app.models.enums import Palace, SchoolContext, Tiangan
from app.models.palace_content import PalaceContent


@dataclass
class Chart:
    """命盘，包含十二宫位内容、流派信息和生年天干。"""

    palaces: Dict[Palace, PalaceContent] = field(default_factory=dict)
    school: SchoolContext = SchoolContext.ZHONGZHOU
    bornTiangan: Optional[Tiangan] = None
    ming_dizhi: int = 2  # 命宫所在地支索引，默认寅(2)

    def get_palace(self, palace: Palace) -> PalaceContent:
        """获取指定宫位的内容，不存在则返回空内容。"""
        return self.palaces.get(palace, PalaceContent())

    def set_palace(self, palace: Palace, content: PalaceContent) -> None:
        """设置指定宫位的内容。"""
        self.palaces[palace] = content

    def to_dict(self) -> Dict[str, Any]:
        """序列化为字典。"""
        return {
            "palaces": {
                p.display_name: pc.to_dict() for p, pc in self.palaces.items()
            },
            "school": self.school.value,
            "bornTiangan": self.bornTiangan.value if self.bornTiangan else None,
            "mingDizhi": self.ming_dizhi,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Chart":
        """从字典反序列化。"""
        _NAME_TO_PALACE = {
            "命宫": Palace.MING, "兄弟宫": Palace.XIONGDI,
            "夫妻宫": Palace.FUCI, "子女宫": Palace.ZINV,
            "财帛宫": Palace.CAIBO, "疾厄宫": Palace.JIE,
            "迁移宫": Palace.QIANYI, "交友宫": Palace.JIAOYOU,
            "官禄宫": Palace.GUANLU, "田宅宫": Palace.TIANZHAI,
            "福德宫": Palace.FUDE, "父母宫": Palace.FUMU,
        }
        palaces = {}
        for name, pc_data in data.get("palaces", {}).items():
            palace = _NAME_TO_PALACE.get(name)
            if palace is not None:
                palaces[palace] = PalaceContent.from_dict(pc_data)
        school = SchoolContext(data.get("school", "中州派"))
        born_tg = Tiangan(data["bornTiangan"]) if data.get("bornTiangan") else None
        return cls(
            palaces=palaces,
            school=school,
            bornTiangan=born_tg,
            ming_dizhi=data.get("mingDizhi", 2),
        )
