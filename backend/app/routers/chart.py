"""命盘路由 - Chart Router."""

import uuid
from typing import Dict

from fastapi import APIRouter, HTTPException

from app.models.enums import SchoolContext
from app.models.chart import Chart
from app.services.star_placement import StarPlacementService
from app.schemas.requests import (
    ApiResponse, GenerateChartRequest, ChartResponse, PalaceContentResponse,
)

router = APIRouter(prefix="/chart", tags=["chart"])

# 内存存储
_chart_store: Dict[str, Chart] = {}


@router.post("/generate", response_model=ApiResponse)
async def generate_chart(req: GenerateChartRequest) -> ApiResponse:
    """生成命盘。"""
    try:
        school = SchoolContext(req.school)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"不支持的流派: {req.school}")

    chart = StarPlacementService.generate_chart(
        birth_year=req.birth_year,
        birth_month=req.birth_month,
        birth_day=req.birth_day,
        birth_hour=req.birth_hour,
        school=school,
    )

    chart_id = str(uuid.uuid4())
    _chart_store[chart_id] = chart

    chart_dict = chart.to_dict()
    palaces_response: Dict[str, PalaceContentResponse] = {}
    for name, pc_dict in chart_dict["palaces"].items():
        palaces_response[name] = PalaceContentResponse(
            mainStars=pc_dict.get("mainStars", []),
            selfHua=pc_dict.get("selfHua", []),
            flyingHua=pc_dict.get("flyingHua", []),
            tiangan=pc_dict.get("tiangan"),
        )

    response = ChartResponse(
        chartId=chart_id,
        palaces=palaces_response,
        school=chart_dict["school"],
        bornTiangan=chart_dict.get("bornTiangan"),
        mingDizhi=chart_dict.get("mingDizhi", 2),
    )

    return ApiResponse(code=200, data=response.model_dump(), message="success")


@router.get("/{chart_id}", response_model=ApiResponse)
async def get_chart(chart_id: str) -> ApiResponse:
    """获取命盘。"""
    chart = _chart_store.get(chart_id)
    if chart is None:
        raise HTTPException(status_code=404, detail=f"命盘不存在: {chart_id}")

    chart_dict = chart.to_dict()
    palaces_response: Dict[str, PalaceContentResponse] = {}
    for name, pc_dict in chart_dict["palaces"].items():
        palaces_response[name] = PalaceContentResponse(
            mainStars=pc_dict.get("mainStars", []),
            selfHua=pc_dict.get("selfHua", []),
            flyingHua=pc_dict.get("flyingHua", []),
            tiangan=pc_dict.get("tiangan"),
        )

    response = ChartResponse(
        chartId=chart_id,
        palaces=palaces_response,
        school=chart_dict["school"],
        bornTiangan=chart_dict.get("bornTiangan"),
        mingDizhi=chart_dict.get("mingDizhi", 2),
    )

    return ApiResponse(code=200, data=response.model_dump(), message="success")


def get_chart_store() -> Dict[str, Chart]:
    """获取命盘存储（供其他路由使用）。"""
    return _chart_store
