"""API集成测试 - 使用FastAPI TestClient."""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.routers.chart import get_chart_store


client = TestClient(app)


class TestHealthEndpoints:
    """健康检查端点测试。"""

    def test_root(self) -> None:
        """测试根端点。"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "ShuShu AI"
        assert data["status"] == "running"

    def test_health(self) -> None:
        """测试健康检查端点。"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"


class TestChartGenerateEndpoint:
    """POST /api/chart/generate 端点测试。"""

    def test_generate_chart_success(self) -> None:
        """测试成功生成命盘。"""
        response = client.post("/api/chart/generate", json={
            "birth_year": 1990,
            "birth_month": 6,
            "birth_day": 15,
            "birth_hour": 12,
            "school": "中州派",
        })
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        assert "chartId" in data["data"]
        assert "palaces" in data["data"]
        assert len(data["data"]["palaces"]) == 12

    def test_generate_chart_invalid_school(self) -> None:
        """测试无效流派。"""
        response = client.post("/api/chart/generate", json={
            "birth_year": 1990,
            "birth_month": 6,
            "birth_day": 15,
            "birth_hour": 12,
            "school": "不存在的流派",
        })
        assert response.status_code == 400

    def test_generate_chart_feixing(self) -> None:
        """测试飞星派命盘生成。"""
        response = client.post("/api/chart/generate", json={
            "birth_year": 1990,
            "birth_month": 6,
            "birth_day": 15,
            "birth_hour": 12,
            "school": "飞星派",
        })
        assert response.status_code == 200
        assert response.json()["data"]["school"] == "飞星派"

    def test_get_chart_by_id(self) -> None:
        """测试通过ID获取命盘。"""
        # 先生成一个命盘
        gen_response = client.post("/api/chart/generate", json={
            "birth_year": 1990,
            "birth_month": 6,
            "birth_day": 15,
            "birth_hour": 12,
        })
        chart_id = gen_response.json()["data"]["chartId"]

        # 然后通过ID获取
        get_response = client.get(f"/api/chart/{chart_id}")
        assert get_response.status_code == 200
        assert get_response.json()["data"]["chartId"] == chart_id

    def test_get_chart_not_found(self) -> None:
        """测试获取不存在的命盘。"""
        response = client.get("/api/chart/nonexistent-id")
        assert response.status_code == 404


class TestProofTreeEndpoint:
    """POST /api/proof/tree 端点测试。"""

    def test_proof_tree_success(self) -> None:
        """测试成功获取证明树。"""
        # 生成命盘
        gen_response = client.post("/api/chart/generate", json={
            "birth_year": 1990,
            "birth_month": 6,
            "birth_day": 15,
            "birth_hour": 12,
        })
        chart_id = gen_response.json()["data"]["chartId"]

        # 获取证明树
        proof_response = client.post("/api/proof/tree", json={
            "chart_id": chart_id,
            "school": "中州派",
        })
        assert proof_response.status_code == 200
        data = proof_response.json()["data"]
        assert "trees" in data
        assert len(data["trees"]) > 0

    def test_proof_tree_invalid_chart(self) -> None:
        """测试无效命盘ID获取证明树。"""
        response = client.post("/api/proof/tree", json={
            "chart_id": "nonexistent",
            "school": "中州派",
        })
        assert response.status_code == 404


class TestConservationEndpoint:
    """GET /api/proof/conservation/{chart_id} 端点测试。"""

    def test_conservation_success(self) -> None:
        """测试成功获取守恒检查。"""
        # 生成命盘
        gen_response = client.post("/api/chart/generate", json={
            "birth_year": 1990,
            "birth_month": 6,
            "birth_day": 15,
            "birth_hour": 12,
        })
        chart_id = gen_response.json()["data"]["chartId"]

        # 检查守恒
        cons_response = client.get(f"/api/proof/conservation/{chart_id}")
        assert cons_response.status_code == 200
        data = cons_response.json()["data"]
        assert "conserved" in data
        assert "bornHuaCount" in data
        assert "totalHuaCount" in data

    def test_conservation_born_hua_count(self) -> None:
        """测试生成的命盘生年四化数为4。"""
        gen_response = client.post("/api/chart/generate", json={
            "birth_year": 1990,
            "birth_month": 6,
            "birth_day": 15,
            "birth_hour": 12,
        })
        chart_id = gen_response.json()["data"]["chartId"]

        cons_response = client.get(f"/api/proof/conservation/{chart_id}")
        data = cons_response.json()["data"]
        assert data["bornHuaCount"] == 4, f"生年四化数应为4，实际为{data['bornHuaCount']}"
        assert data["bornConserved"] is True

    def test_conservation_not_found(self) -> None:
        """测试不存在的命盘守恒检查。"""
        response = client.get("/api/proof/conservation/nonexistent")
        assert response.status_code == 404


class TestSchoolListEndpoint:
    """GET /api/school/list 端点测试。"""

    def test_school_list_success(self) -> None:
        """测试成功获取流派列表。"""
        response = client.get("/api/school/list")
        assert response.status_code == 200
        data = response.json()["data"]
        assert "schools" in data
        assert "stepRules" in data
        assert len(data["schools"]) == 3
        assert "中州派" in data["schools"]
        assert "飞星派" in data["schools"]
        assert "惠民派" in data["schools"]


class TestFlyValidateEndpoint:
    """POST /api/fly/validate 端点测试。"""

    def test_validate_fly_success(self) -> None:
        """测试飞宫验证端点。"""
        # 生成命盘
        gen_response = client.post("/api/chart/generate", json={
            "birth_year": 1990,
            "birth_month": 6,
            "birth_day": 15,
            "birth_hour": 12,
        })
        chart_id = gen_response.json()["data"]["chartId"]

        # 验证飞宫
        val_response = client.post("/api/fly/validate", json={
            "chart_id": chart_id,
            "source": "命宫",
            "hua": "禄",
            "target": "兄弟宫",
            "school": "中州派",
        })
        assert val_response.status_code == 200
        data = val_response.json()["data"]
        assert "valid" in data
        assert "sourceHasHua" in data
        assert "targetNeqSource" in data
        assert "stepMatches" in data

    def test_validate_fly_invalid_chart(self) -> None:
        """测试无效命盘ID验证飞宫。"""
        response = client.post("/api/fly/validate", json={
            "chart_id": "nonexistent",
            "source": "命宫",
            "hua": "禄",
            "target": "兄弟宫",
        })
        assert response.status_code == 404

    def test_fly_execute_success(self) -> None:
        """测试飞宫执行端点。"""
        gen_response = client.post("/api/chart/generate", json={
            "birth_year": 1990,
            "birth_month": 6,
            "birth_day": 15,
            "birth_hour": 12,
        })
        chart_id = gen_response.json()["data"]["chartId"]

        fly_response = client.post("/api/fly/execute", json={
            "chart_id": chart_id,
            "palace": "命宫",
            "hua": "禄",
            "school": "中州派",
        })
        assert fly_response.status_code == 200
        data = fly_response.json()["data"]
        assert data["source"] == "命宫"
        assert data["hua"] == "禄"
        assert data["target"] == "兄弟宫"
        assert data["stepOffset"] == 1
