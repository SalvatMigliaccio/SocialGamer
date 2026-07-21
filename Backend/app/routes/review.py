from datetime import datetime

from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session

from app.core.exceptions import DuplicateReviewError, NotOwnerError
from app.database import get_db
from app.models.game import Game
from app.models.review import Review
from app.models.user import User
from app.schemas.review import ReviewCreate, ReviewUpdate, ReviewOut
from app.utils.auth import get_current_user

router = APIRouter(prefix="/reviews", tags=["Reviews"])


# CREATE
@router.post("/create", response_model=ReviewOut)
async def create_review(review_create: ReviewCreate, db: Session = Depends(get_db),
                         current_user: User = Depends(get_current_user)):
    game = db.query(Game).filter(Game.id == review_create.game_id).first()
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    existing = db.query(Review).filter(
        Review.user_id == current_user.id,
        Review.game_id == review_create.game_id,
    ).first()
    if existing:
        raise DuplicateReviewError()

    new_review = Review(
        game_id=review_create.game_id,
        user_id=current_user.id,
        comment=review_create.comment,
        user_rating=review_create.user_rating,
    )
    db.add(new_review)
    db.commit()
    db.refresh(new_review)
    return new_review


# READ ALL by user_id
@router.get("/user/{user_id}", response_model=list[ReviewOut])
async def get_review_by_user(
    user_id: int,
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
):
    return db.query(Review).filter(Review.user_id == user_id).offset(skip).limit(limit).all()


# READ ALL by game_id
@router.get("/game/{game_id}", response_model=list[ReviewOut])
async def get_review_by_game(
    game_id: int,
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    min_rating: int | None = Query(None, ge=1, le=5),
    max_rating: int | None = Query(None, ge=1, le=5),
):
    query = db.query(Review).filter(Review.game_id == game_id)
    if min_rating is not None:
        query = query.filter(Review.user_rating >= min_rating)
    if max_rating is not None:
        query = query.filter(Review.user_rating <= max_rating)
    return query.offset(skip).limit(limit).all()


# READ ALL
@router.get("/", response_model=list[ReviewOut])
async def get_all_reviews(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    min_rating: int | None = Query(None, ge=1, le=5),
    max_rating: int | None = Query(None, ge=1, le=5),
):
    query = db.query(Review)
    if min_rating is not None:
        query = query.filter(Review.user_rating >= min_rating)
    if max_rating is not None:
        query = query.filter(Review.user_rating <= max_rating)
    return query.offset(skip).limit(limit).all()


# UPDATE review
@router.put("/{review_id}", response_model=ReviewOut)
async def update_review(review_id: int, review_update: ReviewUpdate, db: Session = Depends(get_db),
                         current_user: User = Depends(get_current_user)):
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    if review.user_id != current_user.id:
        raise NotOwnerError()

    update_data = review_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(review, field, value)
    review.updated_at = datetime.now()

    db.commit()
    db.refresh(review)
    return review


# DELETE review
@router.delete("/{review_id}")
async def delete_review(review_id: int, db: Session = Depends(get_db),
                         current_user: User = Depends(get_current_user)):
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    if review.user_id != current_user.id:
        raise NotOwnerError()

    db.delete(review)
    db.commit()
    return {"detail": "Review deleted successfully"}
