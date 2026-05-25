"""飞宫路由 - Fly Router."""

from fastapi import APIRouter, HTTPException

from app.models.enums import Palace, Hua, SchoolContext
from app.services.fly_operator import FlyOperator
from app.services.valid_fly import ValidFlyChecker
from app.routers.chart import get_chart_store
from app.schemas.requests import (
    ApiResponse, FlyRequest, FlyResponse, ValidFlyRequest, ValidFlyResponse,
)

router = APIRouter(prefix="/fly", tags=["fly"])

# 宫位名称到枚举的映射
_PALACE_NAME_MAP = {p.display_name: p for p in Palace}


@router.post("/execute", response_model=ApiResponse)
async def execute_fly(req: FlyRequest) -> ApiResponse:
    """执行飞宫操作。"""
    chart_store = get_chart_store()
    chart = chart_store.get(req.chart_id)
    if chart is None:
        raise HTTPException(status_code=404, detail=f"命盘不存在: {req.chart_id}")

    try:
        palace = _PALACE_NAME_MAP.get(req.palace)
        if palace is None:
            raise HTTPException(status_code=400, detail=f"无效宫位: {req.palace}")
        hua = Hua(req.hua)
        school = SchoolContext(req.school)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    fly_op = FlyOperator(school)
    target = fly_op.fly(palace, hua)
    step_offset = fly_op.step(hua)

    response = FlyResponse(
        source=palace.display_name,
        hua=hua.value,
        target=target.display_name,
        stepOffset=step_offset,
    )

    return ApiResponse(code=200, data=response.model_dump(), message="success")


@router.post("/validate", response_model=ApiResponse)
async def validate_fly(req: ValidFlyRequest) -> ApiResponse:
    """验证飞宫操作。"""
    chart_store = get_chart_store()
    chart = chart_store.get(req.chart_id)
    if chart is None:
        raise HTTPException(status_code=404, detail=f"命盘不存在: {req.chart_id}")

    try:
        source = _PALACE_NAME_MAP.get(req.source)
        target = _PALACE_NAME_MAP.get(req.target)
        if source is None:
            raise HTTPException(status_code=400, detail=f"无效源宫位: {req.source}")
        if target is None:
            raise HTTPException(status_code=400, detail=f"无效目标宫位: {req.target}")
        hua = Hua(req.hua)
        school = SchoolContext(req.school)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    fly_op = FlyOperator(school)
    checker = ValidFlyChecker(fly_op)
    result = checker.check(chart, source, hua, target)

    response = ValidFlyResponse(
        valid=result.valid,
        sourceHasHua=result.source_has_hua,
        targetNeqSource=result.target_neq_source,
        stepMatches=result.step_matches,
    )

    return ApiResponse(code=200, data=response.model_dump(), message="success")
