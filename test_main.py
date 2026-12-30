from main import app
from fastapi.testclient import TestClient

client = TestClient(app)


def test_root():
    response = client.get("/")
    assert response.status_code == 200


def test_countries():
    response = client.get("/countries")
    assert response.status_code == 200
    assert sorted(response.json()) == ["England", "France", "Germany", "Italy", "Peru", "Portugal", "Spain"]


def test_cities_for_country_case_insensitive():
    response = client.get("/countries/sPaIn")
    assert response.status_code == 200
    assert response.json() == ["Seville"]


def test_cities_for_unrecognized_country():
    response = client.get("/countries/Atlantis")
    assert response.status_code == 404
    assert response.json() == {"detail": "Country 'Atlantis' not found"}