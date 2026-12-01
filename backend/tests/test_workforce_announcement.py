from datetime import date, time

from app.core.db import db
from app.modules.announcement.models import Announcement, Notification
from app.modules.identity.models import User
from app.modules.organization.models import Branch
from app.modules.workforce.models import Shift


def test_shift_list_is_filtered_by_branch_scope(client, owner_headers, kasir_headers):
    with client.application.app_context():
        kemang = Branch.query.filter_by(code="KMG").one()
        tebet = Branch.query.filter_by(code="TBT").one()
        kemang_id = kemang.id
        owner = User.query.filter_by(email="owner@geprekjuara.test").one()
        db.session.add_all(
            [
                Shift(
                    user_id=owner.id,
                    branch_id=kemang.id,
                    shift_date=date(2026, 12, 1),
                    start_time=time(8),
                    end_time=time(16),
                ),
                Shift(
                    user_id=owner.id,
                    branch_id=tebet.id,
                    shift_date=date(2026, 12, 1),
                    start_time=time(8),
                    end_time=time(16),
                ),
            ]
        )
        db.session.commit()

    response = client.get("/api/v1/shifts", headers=kasir_headers)
    assert response.status_code == 200
    assert {item["branch_id"] for item in response.json} == {kemang_id}


def test_notifications_are_private_to_the_recipient(client, owner_headers):
    with client.application.app_context():
        owner = User.query.filter_by(email="owner@geprekjuara.test").one()
        db.session.add_all(
            [
                Announcement(
                    author_id=owner.id,
                    title="All hands",
                    body="Meeting",
                    audience_type="all",
                ),
                Notification(user_id=owner.id, title="Private", body="For owner"),
                Notification(user_id=owner.id + 1, title="Other", body="Not for owner"),
            ]
        )
        db.session.commit()

    response = client.get("/api/v1/notifications", headers=owner_headers)
    assert response.status_code == 200
    assert [item["title"] for item in response.json] == ["Private"]
