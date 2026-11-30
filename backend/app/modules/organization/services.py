from app.modules.organization.models import Area, Branch, Warehouse


def scoped_areas(claims: dict) -> list[Area]:
    if claims.get("scope_all"):
        return Area.query.order_by(Area.id.asc()).all()
    area_ids = claims.get("area_ids") or []
    branch_ids = claims.get("branch_ids") or []
    if area_ids:
        return Area.query.filter(Area.id.in_(area_ids)).order_by(Area.id.asc()).all()
    if branch_ids:
        return (
            Area.query.join(Branch)
            .filter(Branch.id.in_(branch_ids))
            .distinct()
            .order_by(Area.id.asc())
            .all()
        )
    return []


def scoped_branches(claims: dict) -> list[Branch]:
    if claims.get("scope_all"):
        return Branch.query.order_by(Branch.id.asc()).all()
    area_ids = claims.get("area_ids") or []
    branch_ids = claims.get("branch_ids") or []
    if area_ids:
        return (
            Branch.query.filter(Branch.area_id.in_(area_ids))
            .order_by(Branch.id.asc())
            .all()
        )
    if branch_ids:
        return (
            Branch.query.filter(Branch.id.in_(branch_ids))
            .order_by(Branch.id.asc())
            .all()
        )
    return []


def public_branches() -> list[Branch]:
    return (
        Branch.query.filter_by(is_active=True)
        .order_by(Branch.id.asc())
        .all()
    )


def scoped_warehouses(claims: dict) -> list[Warehouse]:
    if claims.get("scope_all"):
        return Warehouse.query.order_by(Warehouse.id.asc()).all()
    warehouse_ids = claims.get("warehouse_ids") or []
    branch_ids = claims.get("branch_ids") or []
    if warehouse_ids:
        return (
            Warehouse.query.filter(Warehouse.id.in_(warehouse_ids))
            .order_by(Warehouse.id.asc())
            .all()
        )
    if branch_ids:
        return (
            Warehouse.query.filter(Warehouse.branch_id.in_(branch_ids))
            .order_by(Warehouse.id.asc())
            .all()
        )
    return []
