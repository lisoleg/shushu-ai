"""ProofTreeNode dataclass - 飞宫证明树节点模型."""

from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

from app.models.enums import Palace, Hua


@dataclass
class ValidationDetail:
    """ValidFly三条件验证详情。"""

    source_has_hua: bool = False
    target_neq_source: bool = False
    step_matches: bool = False

    @property
    def all_passed(self) -> bool:
        """三个条件全部通过。"""
        return self.source_has_hua and self.target_neq_source and self.step_matches

    def to_dict(self) -> Dict[str, Any]:
        """序列化为字典。"""
        return {
            "sourceHasHua": self.source_has_hua,
            "targetNeqSource": self.target_neq_source,
            "stepMatches": self.step_matches,
        }


@dataclass
class ProofTreeNode:
    """飞宫证明树节点。"""

    id: str
    source: Palace
    hua: Hua
    target: Palace
    valid: bool
    children: List["ProofTreeNode"] = field(default_factory=list)
    step_offset: int = 0
    validation_detail: ValidationDetail = field(default_factory=ValidationDetail)

    def to_dict(self) -> Dict[str, Any]:
        """序列化为字典。"""
        return {
            "id": self.id,
            "source": self.source.display_name,
            "hua": self.hua.value,
            "target": self.target.display_name,
            "valid": self.valid,
            "children": [c.to_dict() for c in self.children],
            "stepOffset": self.step_offset,
            "validationDetail": self.validation_detail.to_dict(),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ProofTreeNode":
        """从字典反序列化。"""
        _NAME_TO_PALACE = {
            "命宫": Palace.MING, "兄弟宫": Palace.XIONGDI,
            "夫妻宫": Palace.FUCI, "子女宫": Palace.ZINV,
            "财帛宫": Palace.CAIBO, "疾厄宫": Palace.JIE,
            "迁移宫": Palace.QIANYI, "交友宫": Palace.JIAOYOU,
            "官禄宫": Palace.GUANLU, "田宅宫": Palace.TIANZHAI,
            "福德宫": Palace.FUDE, "父母宫": Palace.FUMU,
        }
        vd_data = data.get("validationDetail", {})
        validation_detail = ValidationDetail(
            source_has_hua=vd_data.get("sourceHasHua", False),
            target_neq_source=vd_data.get("targetNeqSource", False),
            step_matches=vd_data.get("stepMatches", False),
        )
        children = [ProofTreeNode.from_dict(c) for c in data.get("children", [])]
        return cls(
            id=data["id"],
            source=_NAME_TO_PALACE.get(data.get("source", ""), Palace.MING),
            hua=Hua(data.get("hua", "禄")),
            target=_NAME_TO_PALACE.get(data.get("target", ""), Palace.MING),
            valid=data.get("valid", False),
            children=children,
            step_offset=data.get("stepOffset", 0),
            validation_detail=validation_detail,
        )

    def find_by_id(self, node_id: str) -> Optional["ProofTreeNode"]:
        """在树中递归查找指定ID的节点。"""
        if self.id == node_id:
            return self
        for child in self.children:
            result = child.find_by_id(node_id)
            if result is not None:
                return result
        return None

    def collect_path_to(self, node_id: str, path: Optional[List["ProofTreeNode"]] = None) -> Optional[List["ProofTreeNode"]]:
        """收集从根到目标节点的路径。"""
        if path is None:
            path = []
        path.append(self)
        if self.id == node_id:
            return list(path)
        for child in self.children:
            result = child.collect_path_to(node_id, path)
            if result is not None:
                return result
        path.pop()
        return None
