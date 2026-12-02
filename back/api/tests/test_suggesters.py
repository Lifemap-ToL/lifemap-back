import pytest
from fastapi.testclient import TestClient

from api.main import app


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


class TestSuggest:
    url_en = "/v1/suggest/ncbi/en/"
    url_bad_lang = "/v1/suggest/ncbi/invalid_lang/"
    url_bad_tree = "/v1/suggest/invalid_tree/en/"

    @pytest.mark.parametrize(
        "lang, search, n",
        [
            ("en", "small cats", 6),
            ("fr", "chat", 10),
            ("de", "katze", 10),
            ("es", "gatos", 6),
            ("el", "Γάτα", 9),
        ],
    )
    def test_suggest_lang(self, client: TestClient, lang: str, search: str, n: int):
        with client:
            params = {"search": search}
            response = client.get(f"/v1/suggest/ncbi/{lang}/", params=params)
            assert response.status_code == 200
            res = response.json()
            assert len(res) == n
            assert res[0]["id"] == "9682"

    def test_suggest_n(self, client: TestClient):
        with client:
            params = {"search": "small cats", "n": 3}
            response = client.get(self.url_en, params=params)
            assert response.status_code == 200
            res = response.json()
            assert len(res) == 3

    def test_suggest_markup(self, client: TestClient):
        with client:
            params = {"search": "streptophytina", "remove_markup": False}
            response = client.get(self.url_en, params=params)
            assert response.status_code == 200
            res = response.json()
            assert len(res) == 1
            assert res == [
                {
                    "sci_name": "<b>Streptophytina</b>",
                    "common_name": "",
                    "rank": "subphylum",
                    "id": "131221",
                    "synonyms": "Charophyta/Embryophyta group",
                }
            ]

            params = {"search": "streptophytina", "remove_markup": True}
            response = client.get(self.url_en, params=params)
            assert response.status_code == 200
            res = response.json()
            assert len(res) == 1
            assert res == [
                {
                    "sci_name": "Streptophytina",
                    "common_name": "",
                    "rank": "subphylum",
                    "id": "131221",
                    "synonyms": "Charophyta/Embryophyta group",
                }
            ]

    def test_suggest_robustness(self, client: TestClient):
        with client:
            # Invalid lang
            params = {"search": "homo"}
            response = client.get(self.url_bad_lang, params=params)
            assert response.status_code == 422

            # Invalid tree
            params = {"search": "homo"}
            response = client.get(self.url_bad_tree, params=params)
            assert response.status_code == 422

            # Invalid n
            params = {"search": "homo", "n": 0}
            response = client.get(self.url_en, params=params)
            assert response.status_code == 422
            params = {"search": "homo", "n": 16}
            response = client.get(self.url_en, params=params)
            assert response.status_code == 422
