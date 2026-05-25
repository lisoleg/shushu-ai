"""证明树路由 - Proof Router."""

from fastapi import APIRouter, HTTPException

from app.models.enums import SchoolContext
from app.services.proof_tree import ProofTreeBuilder
from app.services.challenge import ChallengeService
from app.services.conservation import ConservationChecker
from app.routers.chart import get_chart_store
from app.schemas.requests import (
    ApiResponse, ProofTreeRequest, ProofResponse,
    ChallengeRequest, ChallengeResponse, ConservationResponse,
)

router = APIRouter(prefix="/proof", tags=["proof"])


@router.post("/tree", response_model=ApiResponse)
async def get_proof_tree(req: ProofTreeRequest) -> ApiResponse:
    """生成飞宫证明树。"""
    chart_store = get_chart_store()
    chart = chart_store.get(req.chart_id)
    if chart is None:
        raise HTTPException(status_code=404, detail=f"命盘不存在: {req.chart_id}")

    try:
        school = SchoolContext(req.school)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"不支持的流派: {req.school}")

    builder = ProofTreeBuilder(school)
    roots = builder.build(chart)

    response = ProofResponse(
        trees=[r.to_dict() for r in roots]
    )

    return ApiResponse(code=200, data=response.model_dump(), message="success")


@router.post("/challenge", response_model=ApiResponse)
async def challenge_node(req: ChallengeRequest) -> ApiResponse:
    """质疑回溯验证。"""
    chart_store = get_chart_store()
    chart = chart_store.get(req.chart_id)
    if chart is None:
        raise HTTPException(status_code=404, detail=f"命盘不存在: {req.chart_id}")

    try:
        school = SchoolContext(req.school)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"不支持的流派: {req.school}")

    service = ChallengeService(school)
    result = service.challenge(chart, req.node_id)

    response = ChallengeResponse(
        found=result["found"],
        nodeId=result["nodeId"],
        node=result.get("node"),
        path=result.get("path", []),
        pathLength=result.get("pathLength", 0),
        valid=result.get("valid"),
        validationDetail=result.get("validationDetail"),
        message=result.get("message", ""),
    )

    return ApiResponse(code=200, data=response.model_dump(), message="success")


@router.get("/conservation/{chart_id}", response_model=ApiResponse)
async def check_conservation(chart_id: str) -> ApiResponse:
    """验证四化守恒。"""
    chart_store = get_chart_store()
    chart = chart_store.get(chart_id)
    if chart is None:
        raise HTTPException(status_code=404, detail=f"命盘不存在: {chart_id}")

    result = ConservationChecker.check(chart)

    response = ConservationResponse(
        conserved=result["conserved"],
        bornHuaCount=result["bornHuaCount"],
        flyingHuaCount=result["flyingHuaCount"],
        totalHuaCount=result["totalHuaCount"],
        bornConserved=result["bornConserved"],
        totalConserved=result["totalConserved"],
        huaByType=result["huaByType"],
        palaceDetails=result["palaceDetails"],
    )

    return ApiResponse(code=200, data=response.model_dump(), message="success")
