# api/tests/test_api.py
import pytest
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)

def test_health_check():
    """测试健康检查接口"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["msg"] == "success"

def test_create_session():
    """测试创建会话接口"""
    response = client.post("/api/v1/session/create")
    assert response.status_code == 200
    assert "data" in response.json()
    assert isinstance(response.json()["data"], str)

def test_get_stats():
    """测试运营统计接口"""
    response = client.get("/api/v1/stats/")
    assert response.status_code == 200
    assert "total_requests" in response.json()["data"]

def test_list_documents():
    """测试文档列表查询"""
    response = client.get("/api/v1/documents/?page=1&size=5")
    assert response.status_code == 200
    assert "meta" in response.json()

print("✅ 单元测试脚本编写完成，运行命令: pytest api/tests/test_api.py")