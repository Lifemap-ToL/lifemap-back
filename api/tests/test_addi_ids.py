import pytest
from fastapi.testclient import TestClient

from api.main import app


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def equal_sorted(target: list[dict], obtained: list[dict]) -> bool:
    key = lambda x: x["id"]
    return sorted(target, key=key) == sorted(obtained, key=key)


class TestIds:
    url = "/v1/additional/ncbi/ids/"

    def test_ids_get(self, client: TestClient):
        with client:
            params = {"id": [2, 9443]}
            response = client.get(self.url, params=params)
            assert response.status_code == 200
            res = response.json()
            assert res["total"] == 2
            assert sorted([x["id"] for x in res["items"]]) == [2, 9443]
            assert all(x["n_genomes"] > 0 for x in res["items"])

    def test_ids_post(self, client: TestClient):
        with client:
            params = {"id": [2, 9443]}
            response = client.post(self.url, json=params)
            assert response.status_code == 200
            res = response.json()
            assert res["total"] == 2
            assert sorted([x["id"] for x in res["items"]]) == [2, 9443]
            assert all(x["n_genomes"] > 0 for x in res["items"])

    def test_ids_limit(self, client: TestClient):
        with client:
            params = {
                "id": [2, 9443],
                "limit": 1,
            }
            response = client.get(self.url, params=params)
            assert response.status_code == 200
            res = response.json()
            assert res["total"] == 2
            assert len(res["items"]) == 1

    def test_ids_duplicated(self, client: TestClient):
        with client:
            params = {
                "id": [2, 9443, 9443, 2],
            }
            response = client.get(self.url, params=params)
            assert response.status_code == 200
            res = response.json()
            assert res["total"] == 2
            assert len(res["items"]) == 2

    def test_ids_fields(self, client: TestClient):
        with client:
            params = {
                "id": [2, 33154],
                "field": ["ascend"],
            }
            response = client.get(self.url, params=params)
            assert response.status_code == 200
            res = response.json()
            assert res["total"] == 2
            assert equal_sorted(
                res["items"],
                [
                    {
                        "id": 2,
                        "ascend": [0],
                    },
                    {
                        "id": 33154,
                        "ascend": [2759, 0],
                    },
                ],
            )

    def test_ids_fields_post(self, client: TestClient):
        with client:
            params = {
                "id": [2, 33154],
                "field": ["ascend"],
            }
            response = client.post(self.url, json=params)
            assert response.status_code == 200
            res = response.json()
            assert res["total"] == 2
            assert equal_sorted(
                res["items"],
                [
                    {
                        "id": 2,
                        "ascend": [0],
                    },
                    {
                        "id": 33154,
                        "ascend": [2759, 0],
                    },
                ],
            )

    def test_ids_robustness(self, client: TestClient):
        with client:
            # Invalid id value
            params = {"id": [-1]}
            response = client.get(self.url, params=params)
            assert response.status_code == 422

            # Invalid fields
            params = {
                "id": [2, 9443],
                "field": ["invalid"],
            }
            response = client.get(self.url, params=params)
            assert response.status_code == 422

            # Missing param
            params = {}
            response = client.get(self.url, params=params)
            assert response.status_code == 422
