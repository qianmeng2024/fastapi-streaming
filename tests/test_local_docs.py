import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.main import app


@pytest.mark.parametrize("deployment", ["direct", "root_path", "mount"])
def test_docs_use_local_assets(deployment):
    prefix = "/streaming" if deployment != "direct" else ""
    target = app
    if deployment == "mount":
        target = FastAPI()
        target.mount(prefix, app, name="streaming")
    root_path = prefix if deployment == "root_path" else ""

    with TestClient(target, root_path=root_path) as client:
        swagger = client.get(f"{prefix}/docs")
        redoc = client.get(f"{prefix}/redoc")
        for page in (swagger, redoc):
            assert page.status_code == 200
            assert page.headers["content-type"].startswith("text/html")
            assert "https://" not in page.text and "http://" not in page.text
            assert f'href="{prefix}/static/vendor/swagger-favicon.png"' in page.text

        assert f"url: '{prefix}/openapi.json'" in swagger.text
        assert f"'{prefix}/docs/oauth2-redirect'" in swagger.text
        assert '"validatorUrl": null' in swagger.text
        assert f'src="{prefix}/static/vendor/swagger-ui-bundle.js"' in swagger.text
        assert f'href="{prefix}/static/vendor/swagger-ui.css"' in swagger.text
        assert f'spec-url="{prefix}/openapi.json"' in redoc.text
        assert f'src="{prefix}/static/vendor/redoc.standalone.js"' in redoc.text

        assets = {
            "swagger-ui-bundle.js": "javascript",
            "swagger-ui.css": "text/css",
            "swagger-favicon.png": "image/png",
            "redoc.standalone.js": "javascript",
        }
        for filename, content_type in assets.items():
            asset = client.get(f"{prefix}/static/vendor/{filename}")
            assert asset.status_code == 200
            assert content_type in asset.headers["content-type"]
            assert asset.content

        oauth = client.get(f"{prefix}/docs/oauth2-redirect")
        assert oauth.status_code == 200
        assert "Swagger UI: OAuth2 Redirect" in oauth.text

        response = client.get(f"{prefix}/openapi.json")
        assert response.status_code == 200
        assert set(response.json()["paths"]) == {"/api/chat", "/api/health"}

        assert client.head(f"{prefix}/docs").status_code == 200
        assert client.head(f"{prefix}/redoc").status_code == 200


def test_redoc_bundle_loads_its_attribution_logo_locally():
    with TestClient(app) as client:
        script = client.get("/static/vendor/redoc.standalone.js")
        assert script.status_code == 200
        assert b'"static/vendor/redoc-logo-mini.svg"' in script.content
        assert b"https://cdn.redoc.ly/redoc/logo-mini.svg" not in script.content

        logo = client.get("/static/vendor/redoc-logo-mini.svg")
        assert logo.status_code == 200
        assert logo.headers["content-type"].startswith("image/svg+xml")
