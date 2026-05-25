"""PalaceContent dataclass - 宫位内容模型."""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any

from app.models.enums import Hua, Tiangan


@dataclass
class FlyingHuaRecord:
    """飞宫四化记录，记录从哪个宫位飞入的四化。"""

    source: str    # 源宫位名称
    hua: Hua       # 四化类型

    def to_dict(self) -> Dict[str, Any]:
        """序列化为字典。"""
        return {"source": self.source, "hua": self.hua.value}

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "FlyingHuaRecord":
        """从字典反序列化。"""
        return cls(source=data["source"], hua=Hua(data["hua"]))


@dataclass
class PalaceContent:
    """宫位内容，包含主星、自化、飞入四化和天干。"""

    mainStars: List[str] = field(default_factory=list)
    selfHua: List[Hua] = field(default_factory=list)
    flyingHua: List[FlyingHuaRecord] = field(default_factory=list)
    tiangan: Optional[Tiangan] = None

    def to_dict(self) -> Dict[str, Any]:
        """序列化为字典。"""
        return {
            "mainStars": self.mainStars,
            "selfHua": [h.value for h in self.selfHua],
            "flyingHua": [fh.to_dict() for fh in self.flyingHua],
            "tiangan": self.tiangan.value if self.tiangan else None,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PalaceContent":
        """从字典反序列化。"""
        self_hua = [Hua(h) for h in data.get("selfHua", [])]
        flying_hua = [
            FlyingHuaRecord.from_dict(fh) for fh in data.get("flyingHua", [])
        ]
        tiangan = Tiangan(data["tiangan"]) if data.get("tiangan") else None
        return cls(
            mainStars=data.get("mainStars", []),
            selfHua=self_hua,
            flyingHua=flying_hua,
            tiangan=tiangan,
        )

    def has_hua(self, hua: Hua) -> bool:
        """检查宫位是否含有指定四化（含自化和飞入化）。"""
        if hua in self.selfHua:
            return True
        return any(fh.hua == hua for fh in self.flyingHua)

    def all_hua(self) -> List[Hua]:
        """获取宫位所有四化（含自化和飞入化）。"""
        result: List[Hua] = list(self.selfHua)
        for fh in self.flyingHua:
            result.append(fh.hua)
        return result
