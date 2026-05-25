"""Pydantic请求/响应模型定义。"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


# ============ 通用响应 ============

class ApiResponse(BaseModel):
    """统一API响应格式。"""
    code: int = 200
    data: Any = None
    message: str = "success"


# ============ 命盘相关 ============

class GenerateChartRequest(BaseModel):
    """生成命盘请求。"""
    birth_year: int = Field(..., description="出生年（公历）")
    birth_month: int = Field(..., ge=1, le=12, description="出生月（1-12）")
    birth_day: int = Field(..., ge=1, le=31, description="出生日（1-31）")
    birth_hour: int = Field(..., ge=0, le=23, description="出生时（0-23）")
    school: str = Field(default="中州派", description="流派名称")


class PalaceContentResponse(BaseModel):
    """宫位内容响应。"""
    mainStars: List[str] = []
    selfHua: List[str] = []
    flyingHua: List[Dict[str, str]] = []
    tiangan: Optional[str] = None


class ChartResponse(BaseModel):
    """命盘响应。"""
    chartId: str
    palaces: Dict[str, PalaceContentResponse]
    school: str
    bornTiangan: Optional[str] = None
    mingDizhi: int = 2


# ============ 飞宫相关 ============

class FlyRequest(BaseModel):
    """飞宫操作请求。"""
    chart_id: str = Field(..., description="命盘ID")
    palace: str = Field(..., description="源宫位名称")
    hua: str = Field(..., description="四化类型：禄/权/科/忌")
    school: str = Field(default="中州派", description="流派名称")


class FlyResponse(BaseModel):
    """飞宫操作响应。"""
    source: str
    hua: str
    target: str
    stepOffset: int


class ValidFlyRequest(BaseModel):
    """ValidFly验证请求。"""
    chart_id: str = Field(..., description="命盘ID")
    source: str = Field(..., description="源宫位名称")
    hua: str = Field(..., description="四化类型")
    target: str = Field(..., description="声称的目标宫位名称")
    school: str = Field(default="中州派", description="流派名称")


class ValidFlyResponse(BaseModel):
    """ValidFly验证响应。"""
    valid: bool
    sourceHasHua: bool
    targetNeqSource: bool
    stepMatches: bool


# ============ 证明树相关 ============

class ProofTreeRequest(BaseModel):
    """证明树请求。"""
    chart_id: str = Field(..., description="命盘ID")
    school: str = Field(default="中州派", description="流派名称")


class ChallengeRequest(BaseModel):
    """质疑请求。"""
    chart_id: str = Field(..., description="命盘ID")
    node_id: str = Field(..., description="要质疑的节点ID")
    school: str = Field(default="中州派", description="流派名称")


class ProofTreeNodeResponse(BaseModel):
    """证明树节点响应。"""
    id: str
    source: str
    hua: str
    target: str
    valid: bool
    children: List["ProofTreeNodeResponse"] = []
    stepOffset: int = 0
    validationDetail: Dict[str, bool] = {}


ProofTreeNodeResponse.model_rebuild()


class ProofResponse(BaseModel):
    """证明树响应。"""
    trees: List[ProofTreeNodeResponse]


class ChallengeResponse(BaseModel):
    """质疑响应。"""
    found: bool
    nodeId: str
    node: Optional[Dict[str, Any]] = None
    path: List[Dict[str, Any]] = []
    pathLength: int = 0
    valid: Optional[bool] = None
    validationDetail: Optional[Dict[str, bool]] = None
    message: str = ""


class ConservationResponse(BaseModel):
    """守恒检查响应。"""
    conserved: bool
    bornHuaCount: int
    flyingHuaCount: int
    totalHuaCount: int
    bornConserved: bool
    totalConserved: bool
    huaByType: Dict[str, int] = {}
    palaceDetails: List[Dict[str, Any]] = []


# ============ 流派对比相关 ============

class SchoolCompareRequest(BaseModel):
    """流派对比请求。"""
    birth_year: int = Field(..., description="出生年")
    birth_month: int = Field(..., ge=1, le=12, description="出生月")
    birth_day: int = Field(..., ge=1, le=31, description="出生日")
    birth_hour: int = Field(..., ge=0, le=23, description="出生时")
    schools: List[str] = Field(default=["中州派", "飞星派"], description="要对比的流派列表")


class SchoolCompareResponse(BaseModel):
    """流派对比响应。"""
    charts: Dict[str, ChartResponse]
    contradictions: Dict[str, Any]
    stepRuleComparison: Dict[str, Any]
