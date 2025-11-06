import pytest
from app import create_app
from database import db
from models.user import User
from models.book import Book

@pytest.fixture()
def client():
    app = create_app()
    app.config.update(TESTING=True)
    with app.app_context():
        db.drop_all(); db.create_all()
        db.session.add(User(name="Jorge"))
        db.session.add(User(name="Benjamin"))
        db.session.add(Book(title="Matematicas en segundos", author="Paul Parsons"))
        db.session.commit()
    return app.test_client()

def test_borrow_and_return_flow(client):
    r = client.get("/books/"); assert r.status_code == 200
    r = client.post("/books/borrow/1", data={"user_id": 1}, follow_redirects=True)
    assert r.status_code == 200
    r = client.post("/books/return/1", data={"user_id": 2}, follow_redirects=True)
    assert r.status_code == 200
    assert b"Only the person who takes it can return it." in r.data
    r = client.post("/books/return/1", data={"user_id": 1}, follow_redirects=True)
    assert r.status_code == 200