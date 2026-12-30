import json
from os.path import dirname, abspath, join
from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles


current_dir = dirname(abspath(__file__))
wellknown_path = join(current_dir, ".well-known")
historical_data = join(current_dir, "weather.json")

app = FastAPI()
app.mount("/.well-known", StaticFiles(directory=wellknown_path), name="static")


# load historical json data and serialize it:
with open(historical_data, "r") as f:
    data = json.load(f)

@app.get('/')
def root():
    """
    Allows to open the API documentation in the browser directly instead of
    requiring to open the /docs path.
    """
    return RedirectResponse(url='/docs', status_code=301)


@app.get('/countries')
def countries():
    return list(data.keys())


@app.get(
    '/countries/{country}',
    responses={
        404: {
            "description": "Country not found",
            "content": {
                "application/json": {
                    "example": {"detail": "Country 'Unknown' not found"}
                }
            },
        }
    },
)
def cities(country: str):
    """
    Return the cities available for a country.

    Country matching is case-insensitive. Unknown countries return HTTP 404.
    """
    matched_country = next(
        (name for name in data if name.casefold() == country.casefold()),
        None,
    )
    if matched_country is None:
        raise HTTPException(
            status_code=404,
            detail=f"Country '{country}' not found",
        )
    return list(data[matched_country].keys())


@app.get('/countries/{country}/{city}/{month}')
def monthly_average(country: str, city: str, month: str):
    return data[country][city][month]

# Generate the OpenAPI schema:
openapi_schema = app.openapi()
with open(join(wellknown_path, "openapi.json"), "w") as f:
    json.dump(openapi_schema, f)