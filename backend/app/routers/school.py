"""流派路由 - School Router."""

from fastapi import APIRouter, HTTPException

from app.models.enums import SchoolContext
from app.services.school_context import SchoolContextManager
from app.services.star_placement import StarPlacementService
from app.services.contradiction import ContradictionDetector
from app.schemas.requests import (
    ApiResponse, SchoolCompareRequest, SchoolCompareResponse,
    ChartResponse, PalaceContentResponse,
)

router = APIRouter(prefix="/school", tags=["school"])


@router.get("/list", response_model=ApiResponse)
async def list_schools() -> ApiResponse:
    """获取所有流派列表。"""
    names = SchoolContextManager.get_school_names()
    step_rules = {}
    for name in names:
        school = SchoolContext(name)
        rules = SchoolContextManager.get_step_rules(school)
        step_rules[name] = {h.value: offset for h, offset in rules.items()}

    return ApiResponse(
        code=200,
        data={"schools": names, "stepRules": step_rules},
        message="success",
    )


@router.post("/compare", response_model=ApiResponse)
async def compare_schools(req: SchoolCompareRequest) -> ApiResponse:
    """流派对比。"""
    # 解析流派
    schools = []
    for name in req.schools:
        try:
            schools.append(SchoolContext(name))
        except ValueError:
            raise HTTPException(status_code=400, detail=f"不支持的流派: {name}")

    if len(schools) < 2:
        raise HTTPException(status_code=400, detail="至少需要两个流派进行对比")

    # 生成各流派命盘
    charts = {}
    chart_responses = {}
    for school in schools:
        chart = StarPlacementService.generate_chart(
            birth_year=req.birth_year,
            birth_month=req.birth_month,
            birth_day=req.birth_day,
            birth_hour=req.birth_hour,
            school=school,
        )
        charts[school] = chart
        chart_dict = chart.to_dict()
        palaces_response = {}
        for name, pc_dict in chart_dict["palaces"].items():
            palaces_response[name] = PalaceContentResponse(
                mainStars=pc_dict.get("mainStars", []),
                selfHua=pc_dict.get("selfHua", []),
                flyingHua=pc_dict.get("flyingHua", []),
                tiangan=pc_dict.get("tiangan"),
            )
        chart_responses[school.value] = ChartResponse(
            chartId="",
            palaces=palaces_response,
            school=chart_dict["school"],
            bornTiangan=chart_dict.get("bornTiangan"),
            mingDizhi=chart_dict.get("mingDizhi", 2),
        )

    # 检测矛盾
    contradictions = ContradictionDetector.detect(charts)

    # 对比步长规则
    step_comparison = SchoolContextManager.compare(schools)

    response = SchoolCompareResponse(
        charts={k: v.model_dump() for k, v in chart_responses.items()},
        contradictions=contradictions,
        stepRuleComparison=step_comparison,
    )

    return ApiResponse(code=200, data=response.model_dump(), message="success")
