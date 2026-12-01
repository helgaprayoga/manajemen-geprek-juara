from app.core.db import db
from app.modules.organization.models import Branch
from app.modules.workflow.models import Approval, ApprovalRule


def test_approval_inbox_is_role_and_scope_filtered(
    client, owner_headers, area_manager_headers
):
    with client.application.app_context():
        kemang = Branch.query.filter_by(code="KMG").one()
        tebet = Branch.query.filter_by(code="TBT").one()
        db.session.add_all(
            [
                Approval(
                    ref_type="stock_request",
                    ref_id="1",
                    branch_id=kemang.id,
                    summary={"total": 10},
                    approver_role="area_manager",
                ),
                Approval(
                    ref_type="stock_request",
                    ref_id="2",
                    branch_id=tebet.id,
                    summary={"total": 20},
                    approver_role="area_manager",
                ),
            ]
        )
        db.session.commit()

    response = client.get("/api/v1/approvals/inbox", headers=area_manager_headers)
    assert response.status_code == 200
    assert [item["ref_id"] for item in response.json] == ["1", "2"]

    response = client.get("/api/v1/approvals/inbox", headers=owner_headers)
    assert response.status_code == 200
    assert response.json == []


def test_approval_decision_is_written_and_cannot_repeat(client, area_manager_headers):
    with client.application.app_context():
        branch = Branch.query.filter_by(code="KMG").one()
        approval = Approval(
            ref_type="stock_request",
            ref_id="3",
            branch_id=branch.id,
            summary={},
            approver_role="area_manager",
        )
        db.session.add(approval)
        db.session.commit()
        approval_id = approval.id

    response = client.post(
        f"/api/v1/approvals/{approval_id}/decision",
        headers=area_manager_headers,
        json={"decision": "approve", "note": "OK"},
    )
    assert response.status_code == 200
    assert response.json["status"] == "approved"

    response = client.post(
        f"/api/v1/approvals/{approval_id}/decision",
        headers=area_manager_headers,
        json={"decision": "reject"},
    )
    assert response.status_code == 409


def test_approval_rules_crud(client, owner_headers):
    response = client.post(
        "/api/v1/approval-rules",
        headers=owner_headers,
        json={
            "ref_type": "stock_request",
            "threshold_amount": 100000,
            "escalate_to_role": "area_manager",
        },
    )
    assert response.status_code == 201, response.json
    rule_id = response.json["id"]

    response = client.put(
        f"/api/v1/approval-rules/{rule_id}",
        headers=owner_headers,
        json={
            "ref_type": "stock_request",
            "threshold_amount": 200000,
            "escalate_to_role": "owner",
        },
    )
    assert response.status_code == 200
    assert response.json["escalate_to_role"] == "owner"

    response = client.delete(f"/api/v1/approval-rules/{rule_id}", headers=owner_headers)
    assert response.status_code == 204


def test_approval_rule_escalates_after_threshold(client, store_manager_headers):
    with client.application.app_context():
        branch = Branch.query.filter_by(code="KMG").one()
        db.session.add(
            ApprovalRule(
                ref_type="purchase_order",
                threshold_amount=100000,
                escalate_to_role="area_manager",
            )
        )
        approval = Approval(
            ref_type="purchase_order",
            ref_id="PO-1",
            branch_id=branch.id,
            summary={"total": 150000},
            amount=150000,
            approver_role="store_manager",
        )
        db.session.add(approval)
        db.session.commit()
        approval_id = approval.id

    response = client.post(
        f"/api/v1/approvals/{approval_id}/decision",
        headers=store_manager_headers,
        json={"decision": "approve"},
    )
    assert response.status_code == 200
    with client.application.app_context():
        escalated = Approval.query.filter_by(
            ref_type="purchase_order", ref_id="PO-1", approver_role="area_manager"
        ).one()
        assert escalated.status == "pending"
