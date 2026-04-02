from datetime import datetime, timedelta, timezone

from app.models import Snippet


def test_create_snippet(client):
    response = client.post(
        "/snippets",
        json={
            "content": "print('hello')",
            "title": "demo",
            "language": "Python",
            "is_public": True,
            "expires_in_seconds": 60,
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["content"] == "print('hello')"
    assert data["title"] == "demo"
    assert data["language"] == "python"
    assert data["is_public"] is True
    assert data["expires_at"] is not None


def test_create_snippet_with_empty_content_returns_422(client):
    response = client.post(
        "/snippets",
        json={"content": "   "},
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


def test_get_nonexistent_snippet_returns_404(client):
    response = client.get("/snippets/3fa85f64-5717-4562-b3fc-2c963f66afa6")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "snippet_not_found"


def test_get_expired_snippet_returns_410(client, session):
    snippet = Snippet(
        content="expired",
        is_public=True,
        expires_at=datetime.now(timezone.utc) - timedelta(seconds=1),
    )
    session.add(snippet)
    session.commit()

    response = client.get(f"/snippets/{snippet.id}")

    assert response.status_code == 410
    assert response.json()["error"]["code"] == "snippet_expired"


def test_raw_returns_only_content(client, session):
    snippet = Snippet(content="raw text", is_public=False)
    session.add(snippet)
    session.commit()

    response = client.get(f"/snippets/{snippet.id}/raw")

    assert response.status_code == 200
    assert response.text == "raw text"
    assert response.headers["content-type"].startswith("text/plain")


def test_public_list_returns_only_public_and_nonexpired_snippets(
    client, session
):
    visible = Snippet(content="visible", is_public=True, language="python")
    hidden = Snippet(content="hidden", is_public=False, language="python")
    expired = Snippet(
        content="expired",
        is_public=True,
        language="python",
        expires_at=datetime.now(timezone.utc) - timedelta(seconds=1),
    )
    other_language = Snippet(content="sql", is_public=True, language="sql")

    session.add_all([visible, hidden, expired, other_language])
    session.commit()

    response = client.get("/snippets/public", params={"language": "python"})

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["id"] == str(visible.id)
    assert data[0]["language"] == "python"


def test_delete_snippet(client, session):
    snippet = Snippet(content="to delete", is_public=False)
    session.add(snippet)
    session.commit()

    response = client.delete(f"/snippets/{snippet.id}")

    assert response.status_code == 204
    second_response = client.get(f"/snippets/{snippet.id}")
    assert second_response.status_code == 404
