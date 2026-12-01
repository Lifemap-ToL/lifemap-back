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
    url = "/v1/taxa/ncbi/ids/"

    def test_ids_get(self, client: TestClient):
        with client:
            params = {"id": [2, 9682]}
            response = client.get(self.url, params=params)
            assert response.status_code == 200
            res = response.json()
            assert res["total"] == 2
            assert equal_sorted(
                res["items"],
                [{"id": 2, "sci_name": "Bacteria"}, {"id": 9682, "sci_name": "Felis"}],
            )

    def test_ids_post(self, client: TestClient):
        with client:
            params = {"id": [2, 9682]}
            response = client.post(self.url, json=params)
            assert response.status_code == 200
            res = response.json()
            assert res["total"] == 2
            assert equal_sorted(
                res["items"],
                [{"id": 2, "sci_name": "Bacteria"}, {"id": 9682, "sci_name": "Felis"}],
            )

    def test_ids_limit(self, client: TestClient):
        with client:
            params = {
                "id": [2, 9682],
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
                "id": [2, 9682, 9682, 2],
            }
            response = client.get(self.url, params=params)
            assert response.status_code == 200
            res = response.json()
            assert res["total"] == 2
            assert len(res["items"]) == 2

    def test_ids_fields(self, client: TestClient):
        with client:
            params = {
                "id": [2, 9682],
                "field": ["zoom"],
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
                        "zoom": 6,
                    },
                    {
                        "id": 9682,
                        "zoom": 25,
                    },
                ],
            )

    def test_ids_fields_post(self, client: TestClient):
        with client:
            params = {
                "id": [2, 9682],
                "field": ["zoom"],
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
                        "zoom": 6,
                    },
                    {
                        "id": 9682,
                        "zoom": 25,
                    },
                ],
            )

    def test_ids_lang(self, client: TestClient):
        with client:
            params = {"id": [2, 9682], "field": ["id", "rank"], "lang": "fr"}
            response = client.get(self.url, params=params)
            assert response.status_code == 200
            res = response.json()
            assert res["total"] == 2
            assert equal_sorted(
                res["items"],
                [
                    {
                        "id": 2,
                        "rank": "domaine",
                    },
                    {
                        "id": 9682,
                        "rank": "genre",
                    },
                ],
            )

    def test_ids_lang_post(self, client: TestClient):
        with client:
            params = {"id": [2, 9682], "field": ["id", "rank"], "lang": "fr"}
            response = client.post(self.url, json=params)
            assert response.status_code == 200
            res = response.json()
            assert res["total"] == 2
            assert equal_sorted(
                res["items"],
                [
                    {
                        "id": 2,
                        "rank": "domaine",
                    },
                    {
                        "id": 9682,
                        "rank": "genre",
                    },
                ],
            )

    def test_ids_robustness(self, client: TestClient):
        with client:
            # Invalid id value
            params = {"id": [-1]}
            response = client.get(self.url, params=params)
            assert response.status_code == 422

            # Invalid lang
            params = {"id": [2, 9682], "lang": "invalid"}
            response = client.get(self.url, params=params)
            assert response.status_code == 422

            # Invalid fields
            params = {
                "id": [2, 9682],
                "field": ["invalid"],
            }
            response = client.get(self.url, params=params)
            assert response.status_code == 422

            # Missing param
            params = {}
            response = client.get(self.url, params=params)
            assert response.status_code == 422
