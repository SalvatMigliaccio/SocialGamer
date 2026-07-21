# app/routes/games.py

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.game import Game
from app.models.review import Review
from app.models.user import User
from app.schemas.game import GameCreate, GameUpdate, GameOut
from app.utils.auth import get_current_user
from app.utils.rawg import search_games, fetch_game_by_slug


router = APIRouter(prefix="/games", tags=["Games"])


def _to_game_out(game: Game, average_rating: float | None, review_count: int) -> GameOut:
    return GameOut(
        id=game.id,
        name=game.name,
        release_year=game.release_year,
        cover_url=game.cover_url,
        summary=game.summary,
        genre=game.genre,
        platform=game.platform,
        metacritic_score=game.metacritic_score,
        average_rating=round(average_rating, 2) if average_rating is not None else None,
        review_count=review_count,
    )


def _with_rating_stats(db: Session, games: list[Game]) -> list[GameOut]:
    game_ids = [game.id for game in games]
    stats_by_game_id: dict[int, tuple[float, int]] = {}
    if game_ids:
        stats = (
            db.query(Review.game_id, func.avg(Review.user_rating), func.count(Review.id))
            .filter(Review.game_id.in_(game_ids))
            .group_by(Review.game_id)
            .all()
        )
        stats_by_game_id = {game_id: (avg_rating, count) for game_id, avg_rating, count in stats}

    return [
        _to_game_out(game, *stats_by_game_id.get(game.id, (None, 0)))
        for game in games
    ]


# CREATE
@router.post("/", response_model=GameOut)
def create_game(game: GameCreate, db: Session = Depends(get_db)):
    db_game = db.query(Game).filter(Game.rawg_id == game.rawg_id).first()
    if db_game:
        raise HTTPException(status_code=400, detail="Game already exists")

    new_game = Game(**game.model_dump())
    db.add(new_game)
    db.commit()
    db.refresh(new_game)
    return _with_rating_stats(db, [new_game])[0]


# READ ALL
@router.get("/", response_model=list[GameOut])
def get_all_games(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    genre: str | None = Query(None),
    platform: str | None = Query(None),
    name: str | None = Query(None),
    release_year: int | None = Query(None),
):
    query = db.query(Game)
    if genre:
        query = query.filter(Game.genre.ilike(f"%{genre}%"))
    if platform:
        query = query.filter(Game.platform.ilike(f"%{platform}%"))
    if name:
        query = query.filter(Game.name.ilike(f"%{name}%"))
    if release_year:
        query = query.filter(Game.release_year == release_year)

    games = query.offset(skip).limit(limit).all()
    return _with_rating_stats(db, games)


# READ BY ID
@router.get("/{game_id}", response_model=GameOut)
def get_game_by_id(game_id: int, db: Session = Depends(get_db)):
    game = db.query(Game).filter(Game.id == game_id).first()
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    return _with_rating_stats(db, [game])[0]


# UPDATE
@router.put("/{game_id}", response_model=GameOut)
def update_game(game_id: int, game_update: GameUpdate, db: Session = Depends(get_db),
                 current_user: User = Depends(get_current_user)):
    game = db.query(Game).filter(Game.id == game_id).first()
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    for key, value in game_update.model_dump(exclude_unset=True).items():
        setattr(game, key, value)

    db.commit()
    db.refresh(game)
    return _with_rating_stats(db, [game])[0]


# DELETE
@router.delete("/{game_id}")
def delete_game(game_id: int, db: Session = Depends(get_db),
                 current_user: User = Depends(get_current_user)):
    game = db.query(Game).filter(Game.id == game_id).first()
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    db.delete(game)
    db.commit()
    return {"detail": "Game deleted"}


# RAWG SEARCH
@router.post("/import/", response_model=GameOut)
def import_game_from_rawg(name: str, db: Session = Depends(get_db)):
    """
    Cerca un gioco da RAWG e lo importa nel database
    """
    results = search_games(name)
    if not results:
        raise HTTPException(status_code=404, detail="Nessun gioco trovato")

    rawg_game = results[0]  # prendiamo il primo risultato
    slug = rawg_game["slug"]

    detailed = fetch_game_by_slug(slug)
    if not detailed:
        raise HTTPException(status_code=400, detail="Errore nel recupero dati RAWG")

    # Controllo duplicati
    existing = db.query(Game).filter(Game.rawg_id == detailed["id"]).first()
    if existing:
        return _with_rating_stats(db, [existing])[0]

    new_game = Game(
        rawg_id=detailed["id"],
        name=detailed["name"],
        release_year=int(detailed["released"].split("-")[0]) if detailed.get("released") else None,
        cover_url=detailed["background_image"],
        summary=detailed.get("description_raw"),
        genre=", ".join([genre["name"] for genre in detailed.get("genres", [])]),
        platform=", ".join([p["platform"]["name"] for p in detailed.get("platforms", [])]),
        metacritic_score=detailed.get("metacritic")
    )

    db.add(new_game)
    db.commit()
    db.refresh(new_game)
    return _with_rating_stats(db, [new_game])[0]
