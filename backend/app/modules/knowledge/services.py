from datetime import UTC, datetime

from sqlalchemy import or_, select
from werkzeug.exceptions import BadRequest, NotFound

from app.core.db import db
from app.modules.knowledge.models import (
    ArticleTag,
    ArticleVersion,
    KnowledgeArticle,
    Tag,
    TrainingModule,
    TrainingProgress,
    TrainingQuestion,
)


def _now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def _can_manage(claims: dict) -> bool:
    permissions = claims.get("permissions") or []
    return "*" in permissions or "knowledge.write" in permissions


def _slug(name: str) -> str:
    return "-".join(name.strip().lower().split())


def _get_or_create_tag(name: str) -> Tag:
    slug = _slug(name)
    tag = Tag.query.filter_by(slug=slug).first()
    if tag:
        return tag
    tag = Tag(name=name.strip(), slug=slug)
    db.session.add(tag)
    db.session.flush()
    return tag


def _set_tags(article: KnowledgeArticle, names: list[str]) -> None:
    seen: list[Tag] = []
    for name in names:
        cleaned = name.strip()
        if not cleaned:
            continue
        tag = _get_or_create_tag(cleaned)
        if tag not in seen:
            seen.append(tag)
    article.tags = seen


def _tag_article_ids(pattern: str):
    return (
        select(ArticleTag.article_id)
        .join(Tag, Tag.id == ArticleTag.tag_id)
        .where(Tag.name.ilike(pattern))
    )


def list_articles(
    claims: dict,
    *,
    page: int,
    per_page: int,
    query: str | None = None,
    article_type: str | None = None,
    tag: str | None = None,
    status: str | None = None,
) -> tuple[list[KnowledgeArticle], int]:
    manage = _can_manage(claims)
    statement = KnowledgeArticle.query.filter_by(is_active=True)
    if manage:
        if status:
            statement = statement.filter(KnowledgeArticle.status == status)
    else:
        statement = statement.filter(KnowledgeArticle.status == "published")
    if article_type:
        statement = statement.filter(KnowledgeArticle.type == article_type)
    if tag:
        statement = statement.filter(
            KnowledgeArticle.id.in_(_tag_article_ids(f"%{tag}%"))
        )
    if query:
        pattern = f"%{query}%"
        statement = statement.filter(
            or_(
                KnowledgeArticle.title.ilike(pattern),
                KnowledgeArticle.summary.ilike(pattern),
                KnowledgeArticle.body.ilike(pattern),
                KnowledgeArticle.id.in_(_tag_article_ids(pattern)),
            )
        )
    statement = statement.order_by(
        KnowledgeArticle.updated_at.desc(), KnowledgeArticle.id.desc()
    )
    total = statement.count()
    items = statement.offset((page - 1) * per_page).limit(per_page).all()
    return items, total


def get_article(article_id: int, claims: dict) -> KnowledgeArticle:
    article = db.session.get(KnowledgeArticle, article_id)
    if not article or not article.is_active:
        raise NotFound("Artikel tidak ditemukan")
    if not _can_manage(claims) and article.status != "published":
        raise NotFound("Artikel tidak ditemukan")
    return article


def create_article(data: dict, claims: dict) -> KnowledgeArticle:
    status = data["status"]
    article = KnowledgeArticle(
        type=data["type"],
        title=data["title"],
        summary=data.get("summary"),
        body=data["body"],
        current_version=1,
        status=status,
        author_id=claims.get("user_id"),
        published_at=_now() if status == "published" else None,
        is_active=data["is_active"],
    )
    db.session.add(article)
    db.session.flush()
    _set_tags(article, data.get("tags") or [])
    db.session.add(
        ArticleVersion(
            article_id=article.id,
            version=1,
            title=article.title,
            summary=article.summary,
            body=article.body,
            note=data.get("note") or "Versi awal dibuat.",
            changed_by=claims.get("user_id"),
        )
    )
    db.session.commit()
    return article


def update_article(article_id: int, data: dict, claims: dict) -> KnowledgeArticle:
    article = get_article(article_id, claims)
    article.type = data["type"]
    article.title = data["title"]
    article.summary = data.get("summary")
    article.body = data["body"]
    article.status = data["status"]
    article.is_active = data["is_active"]
    if article.status == "published" and not article.published_at:
        article.published_at = _now()
    article.current_version += 1
    _set_tags(article, data.get("tags") or [])
    db.session.add(
        ArticleVersion(
            article_id=article.id,
            version=article.current_version,
            title=article.title,
            summary=article.summary,
            body=article.body,
            note=data.get("note") or "Perubahan artikel disimpan.",
            changed_by=claims.get("user_id"),
        )
    )
    db.session.commit()
    return article


def list_versions(article_id: int, claims: dict) -> list[ArticleVersion]:
    article = get_article(article_id, claims)
    return article.versions


def list_tags() -> list[Tag]:
    return Tag.query.order_by(Tag.name.asc()).all()


def list_modules(claims: dict) -> list[TrainingModule]:
    statement = TrainingModule.query
    if not _can_manage(claims):
        statement = statement.filter_by(is_active=True)
    return statement.order_by(TrainingModule.title.asc()).all()


def _module_payload(module: TrainingModule, include_answers: bool) -> dict:
    payload = {
        "id": module.id,
        "title": module.title,
        "category": module.category,
        "description": module.description,
        "content": module.content,
        "is_active": module.is_active,
        "question_count": module.question_count,
        "created_at": module.created_at,
        "updated_at": module.updated_at,
    }
    questions = []
    for question in module.questions:
        item = {
            "id": question.id,
            "prompt": question.prompt,
            "options": question.options,
            "position": question.position,
        }
        if include_answers:
            item["correct_index"] = question.correct_index
        questions.append(item)
    payload["questions"] = questions
    return payload


def get_module(module_id: int, claims: dict) -> dict:
    module = db.session.get(TrainingModule, module_id)
    if not module:
        raise NotFound("Modul pelatihan tidak ditemukan")
    manage = _can_manage(claims)
    if not manage and not module.is_active:
        raise NotFound("Modul pelatihan tidak ditemukan")
    return _module_payload(module, manage)


def create_module(data: dict, claims: dict) -> dict:
    module = TrainingModule(
        title=data["title"],
        category=data.get("category") or "Umum",
        description=data.get("description"),
        content=data.get("content"),
        is_active=data["is_active"],
    )
    db.session.add(module)
    db.session.flush()
    for question in data.get("questions") or []:
        options = question["options"]
        correct_index = question["correct_index"]
        if correct_index >= len(options):
            raise BadRequest("correct_index harus menunjuk salah satu opsi jawaban")
        db.session.add(
            TrainingQuestion(
                module_id=module.id,
                prompt=question["prompt"],
                options=options,
                correct_index=correct_index,
                position=question.get("position", 0),
            )
        )
    db.session.commit()
    return _module_payload(module, True)


def submit_training(module_id: int, data: dict, claims: dict) -> TrainingProgress:
    module = db.session.get(TrainingModule, module_id)
    if not module or not module.is_active:
        raise NotFound("Modul pelatihan tidak ditemukan")
    questions = module.questions
    answers = data["answers"]
    if len(answers) != len(questions):
        raise BadRequest("Jumlah jawaban harus sama dengan jumlah soal modul")
    correct = sum(
        1
        for question, answer in zip(questions, answers, strict=False)
        if question.correct_index == answer
    )
    score = round(correct * 100 / len(questions)) if questions else 0
    progress = TrainingProgress.query.filter_by(
        user_id=claims["user_id"], module_id=module.id
    ).first()
    if not progress:
        progress = TrainingProgress(user_id=claims["user_id"], module_id=module.id)
        db.session.add(progress)
    progress.score = score
    progress.completed_at = _now()
    db.session.commit()
    return progress


def list_progress(claims: dict) -> list[TrainingProgress]:
    return (
        TrainingProgress.query.filter_by(user_id=claims["user_id"])
        .order_by(TrainingProgress.updated_at.desc())
        .all()
    )
