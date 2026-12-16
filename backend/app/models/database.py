from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Boolean, BigInteger, event
from sqlalchemy.engine import Engine
import sqlite3
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/gamesofibmbob.db")

# SQLite nécessite connect_args={"check_same_thread": False}
_connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=_connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Activer les clés étrangères sur SQLite
@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_conn, _):
    if isinstance(dbapi_conn, sqlite3.Connection):
        dbapi_conn.execute("PRAGMA foreign_keys=ON")
        dbapi_conn.execute("PRAGMA journal_mode=WAL")


class Video(Base):
    __tablename__ = "videos"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    # Saison / épisode
    season = Column(Integer, default=1)                     # numéro de saison (1, 2, …)
    episode_number = Column(Integer)                        # numéro de l'épisode dans la saison
    # Maison IBM révélée par cet épisode
    house = Column(String(100))                             # ex: "watsonx", "Orchestrate", …
    house_color = Column(String(20))                        # couleur hex de la maison, ex: "#7c5cd8"
    house_icon = Column(String(10))                         # emoji, ex: "🤖"
    house_motto = Column(String(255))                       # devise de la maison
    # Champs communs
    category = Column(String(100))                          # catégorie thématique (peut différer de house)
    tags = Column(String(500))
    duration = Column(String(20))                           # ex: "1:23:45"
    published = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    view_count = Column(Integer, default=0)
    download_count = Column(Integer, default=0)
    # ── YouTube ──────────────────────────────────────────────────────────────
    youtube_id = Column(String(20))                         # ID de la vidéo YouTube (ex: dQw4w9WgXcQ)
    youtube_url = Column(String(200))                       # URL complète (calculée)
    # ── Box.com ───────────────────────────────────────────────────────────────
    box_url = Column(String(500))                           # Lien Box.com de téléchargement direct
    # ── Thumbnail personnalisée ───────────────────────────────────────────────
    thumbnail_url = Column(String(500))                     # URL vignette personnalisée (priorité sur YouTube)


class DownloadRequest(Base):
    __tablename__ = "download_requests"

    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, nullable=False)
    video_title = Column(String(255))
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(255), nullable=False)
    company = Column(String(255), nullable=False)
    job_title = Column(String(150))
    phone = Column(String(50))
    country = Column(String(100))
    gdpr_consent = Column(Boolean, nullable=False)
    newsletter_consent = Column(Boolean, default=False)
    ip_address = Column(String(45))
    user_agent = Column(Text)
    requested_at = Column(DateTime, default=datetime.utcnow)
    download_token = Column(String(64), unique=True)        # token unique pour le lien de téléchargement
    token_used = Column(Boolean, default=False)
    token_expires_at = Column(DateTime)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    Base.metadata.create_all(bind=engine)
    _run_migrations()


def _run_migrations():
    """Applique les migrations de colonnes manquantes (ALTER TABLE ADD COLUMN IF NOT EXISTS)."""
    migrations = [
        # Format : (table, colonne, définition SQL)
        ("videos", "box_url",         "VARCHAR(500)"),
        ("videos", "thumbnail_url",   "VARCHAR(500)"),
        ("videos", "youtube_id", "VARCHAR(20)"),
        ("videos", "youtube_url","VARCHAR(200)"),
    ]
    with engine.connect() as conn:
        for table, column, col_def in migrations:
            try:
                if DATABASE_URL.startswith("sqlite"):
                    # SQLite ne supporte pas IF NOT EXISTS sur ADD COLUMN
                    result = conn.execute(
                        __import__("sqlalchemy").text(f"PRAGMA table_info({table})")
                    )
                    existing = [row[1] for row in result]
                    if column not in existing:
                        conn.execute(__import__("sqlalchemy").text(
                            f"ALTER TABLE {table} ADD COLUMN {column} {col_def}"
                        ))
                        conn.commit()
                        print(f"✅ Migration: ajout colonne {table}.{column}")
                else:
                    # PostgreSQL supporte ADD COLUMN IF NOT EXISTS
                    conn.execute(__import__("sqlalchemy").text(
                        f"ALTER TABLE {table} ADD COLUMN IF NOT EXISTS {column} {col_def}"
                    ))
                    conn.commit()
                    print(f"✅ Migration: colonne {table}.{column} vérifiée")
            except Exception as e:
                print(f"⚠️  Migration {table}.{column}: {e}")
