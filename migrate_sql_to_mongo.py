"""
migrate_sql_to_mongo.py
-----------------------
Migron të dhënat nga SQLite (Relational) → MongoDB (NoSQL)
me transformime të derivuara dhe error handling të plotë.
Projekti: UEFA Euro 2024 Analytics
Autori: Vullnet Sherifi (131791) — SEEU 2025/26
"""

import sqlite3
import logging
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, BulkWriteError

# ── Konfiguro logging ──
logging.basicConfig(
    filename="migration.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
log = logging.getLogger()

def get_sqlite():
    """Lidhu me SQLite dhe kthe connection."""
    try:
        conn = sqlite3.connect("football_euro2024.db")
        conn.row_factory = sqlite3.Row
        log.info("✅ Lidhja me SQLite u krijua.")
        return conn
    except Exception as e:
        log.error(f"❌ Gabim lidhja SQLite: {e}")
        raise

def get_mongo():
    """Lidhu me MongoDB Atlas dhe kthe databazën."""
    try:
        client = MongoClient(
            "mongodb+srv://vs31791_db_user:wJaTgw1KWjYKclK3@football-analytics.wzeuhrt.mongodb.net/?appName=football-analytics",
            serverSelectionTimeoutMS=5000
        )
        client.admin.command("ping")
        db = client["football_euro2024_v2"]
        log.info("✅ Lidhja me MongoDB u krijua.")
        return db
    except ConnectionFailure as e:
        log.error(f"❌ Gabim lidhja MongoDB: {e}")
        raise

def migrate_teams(cursor, db):
    """Migro ekipet nga SQLite → MongoDB."""
    try:
        db.teams.drop()
        cursor.execute("SELECT * FROM teams")
        rows = cursor.fetchall()
        if not rows:
            raise ValueError("Tabela teams është bosh!")
        docs = [dict(r) for r in rows]
        db.teams.insert_many(docs)
        log.info(f"✅ Teams: {len(docs)} ekipe u migruan.")
        print(f"✅ {len(docs)} ekipe u migruan!")
    except BulkWriteError as e:
        log.error(f"❌ BulkWriteError teams: {e.details}")
        raise
    except Exception as e:
        log.error(f"❌ Gabim teams: {e}")
        raise

def migrate_matches(cursor, db):
    """
    Migro ndeshjet me fushat e derivuara:
    - total_goals: shuma e golave
    - result: home_win / away_win / draw
    - goal_difference: diferenca absolute
    - cards_in_match: kartona total në ndeshje
    """
    try:
        db.matches.drop()
        cursor.execute("""
            SELECT m.*, ht.team_name as home_team_name,
                   at.team_name as away_team_name
            FROM matches m
            JOIN teams ht ON m.home_team_id = ht.team_id
            JOIN teams at ON m.away_team_id = at.team_id
        """)
        rows = cursor.fetchall()
        if not rows:
            raise ValueError("Tabela matches është bosh!")

        docs = []
        skipped = 0
        for m in rows:
            try:
                m = dict(m)

                # Validim i të dhënave
                if m["home_score"] < 0 or m["away_score"] < 0:
                    log.warning(f"⚠️ Ndeshje me score negative: {m['match_id']} — skip")
                    skipped += 1
                    continue
                if not m["match_date"] or not m["stage"]:
                    log.warning(f"⚠️ Ndeshje me të dhëna të mangëta: {m['match_id']} — skip")
                    skipped += 1
                    continue

                # Transformim 1: total_goals
                total_goals = m["home_score"] + m["away_score"]

                # Transformim 2: result
                if m["home_score"] > m["away_score"]:
                    result = "home_win"
                elif m["away_score"] > m["home_score"]:
                    result = "away_win"
                else:
                    result = "draw"

                # Transformim 3: goal_difference
                goal_difference = abs(m["home_score"] - m["away_score"])

                # Transformim 4: cards_in_match
                cards = cursor.execute("""
                    SELECT COUNT(*) FROM events
                    WHERE match_id=? AND event_type='Bad Behaviour'
                """, (m["match_id"],)).fetchone()[0]

                doc = {
                    "match_id": m["match_id"],
                    "match_date": m["match_date"],
                    "stage": m["stage"],
                    "home_team": {
                        "team_id": m["home_team_id"],
                        "team_name": m["home_team_name"],
                        "score": m["home_score"]
                    },
                    "away_team": {
                        "team_id": m["away_team_id"],
                        "team_name": m["away_team_name"],
                        "score": m["away_score"]
                    },
                    # Fushat e derivuara
                    "total_goals": total_goals,
                    "result": result,
                    "goal_difference": goal_difference,
                    "cards_in_match": cards
                }
                docs.append(doc)
            except Exception as e:
                log.warning(f"⚠️ Gabim në ndeshjen {m.get('match_id','?')}: {e} — skip")
                skipped += 1
                continue

        db.matches.insert_many(docs)
        log.info(f"✅ Matches: {len(docs)} ndeshje u migruan, {skipped} u anashkaluan.")
        print(f"✅ {len(docs)} ndeshje u migruan! ({skipped} skip)")
    except BulkWriteError as e:
        log.error(f"❌ BulkWriteError matches: {e.details}")
        raise
    except Exception as e:
        log.error(f"❌ Gabim matches: {e}")
        raise

def migrate_players(cursor, db):
    """
    Migro lojtarët me statistika të derivuara:
    - total_goals, total_shots, shots_on_target
    - accurate_passes, total_dribbles, total_fouls
    - goalkeeper_saves, shot_efficiency_pct
    - performance_score (fushë e kompozuar)
    """
    try:
        db.players.drop()
        cursor.execute("""
            SELECT p.*, t.team_name,
                COUNT(CASE WHEN e.event_type='Shot' THEN 1 END) as total_shots,
                COUNT(CASE WHEN e.event_type='Shot' AND e.outcome='Goal' THEN 1 END) as total_goals,
                COUNT(CASE WHEN e.event_type='Shot' AND e.outcome IN
                    ('Saved','Saved To Post','Saved Off Target') THEN 1 END) as shots_on_target,
                COUNT(CASE WHEN e.event_type='Pass' THEN 1 END) as total_passes,
                COUNT(CASE WHEN e.event_type='Pass' AND e.outcome IS NULL THEN 1 END) as accurate_passes,
                COUNT(CASE WHEN e.event_type='Dribble' AND e.outcome='Complete' THEN 1 END) as total_dribbles,
                COUNT(CASE WHEN e.event_type='Foul Committed' THEN 1 END) as total_fouls,
                COUNT(CASE WHEN e.event_type='Bad Behaviour' THEN 1 END) as total_cards,
                COUNT(CASE WHEN e.event_type='Goal Keeper' THEN 1 END) as goalkeeper_saves
            FROM players p
            JOIN teams t ON p.team_id = t.team_id
            LEFT JOIN events e ON p.player_id = e.player_id
            GROUP BY p.player_id
        """)
        rows = cursor.fetchall()
        if not rows:
            raise ValueError("Tabela players është bosh!")

        docs = []
        skipped = 0
        for p in rows:
            try:
                p = dict(p)

                # Validim
                if not p["player_name"] or not p["player_name"].strip():
                    log.warning(f"⚠️ Lojtar pa emër: {p.get('player_id','?')} — skip")
                    skipped += 1
                    continue

                # Transformim 5: shot_efficiency_pct
                efficiency = 0.0
                if p["total_shots"] > 0:
                    efficiency = round((p["total_goals"] / p["total_shots"]) * 100, 1)

                # Transformim 6: performance_score (score i kompozuar)
                performance_score = round(
                    (p["total_goals"] * 10) +
                    (p["total_dribbles"] * 2) +
                    (p["accurate_passes"] * 0.5) +
                    (p["shots_on_target"] * 3) +
                    (p["goalkeeper_saves"] * 4) -
                    (p["total_fouls"] * 1),
                    2
                )

                doc = {
                    "player_id": p["player_id"],
                    "player_name": p["player_name"].strip(),
                    "team": {
                        "team_id": p["team_id"],
                        "team_name": p["team_name"]
                    },
                    "stats": {
                        "total_shots": p["total_shots"],
                        "total_goals": p["total_goals"],
                        "shots_on_target": p["shots_on_target"],
                        "total_passes": p["total_passes"],
                        "accurate_passes": p["accurate_passes"],
                        "total_dribbles": p["total_dribbles"],
                        "total_fouls": p["total_fouls"],
                        "total_cards": p["total_cards"],
                        "goalkeeper_saves": p["goalkeeper_saves"],
                        "shot_efficiency_pct": efficiency,
                        "performance_score": performance_score
                    }
                }
                docs.append(doc)
            except Exception as e:
                log.warning(f"⚠️ Gabim lojtari {p.get('player_id','?')}: {e} — skip")
                skipped += 1
                continue

        db.players.insert_many(docs)
        log.info(f"✅ Players: {len(docs)} lojtarë u migruan, {skipped} u anashkaluan.")
        print(f"✅ {len(docs)} lojtarë u migruan me statistika! ({skipped} skip)")
    except BulkWriteError as e:
        log.error(f"❌ BulkWriteError players: {e.details}")
        raise
    except Exception as e:
        log.error(f"❌ Gabim players: {e}")
        raise

def migrate_events(cursor, db):
    """Migro eventet nga SQLite → MongoDB."""
    try:
        db.events.drop()
        cursor.execute("SELECT * FROM events")
        rows = cursor.fetchall()
        if not rows:
            raise ValueError("Tabela events është bosh!")
        docs = []
        skipped = 0
        for e in rows:
            try:
                e = dict(e)
                if not e["event_id"] or not e["event_type"]:
                    log.warning(f"⚠️ Event i pavlefshëm — skip")
                    skipped += 1
                    continue
                docs.append(e)
            except Exception as ex:
                log.warning(f"⚠️ Gabim event: {ex} — skip")
                skipped += 1
                continue
        db.events.insert_many(docs)
        log.info(f"✅ Events: {len(docs)} evente u migruan, {skipped} u anashkaluan.")
        print(f"✅ {len(docs)} evente u migruan! ({skipped} skip)")
    except BulkWriteError as e:
        log.error(f"❌ BulkWriteError events: {e.details}")
        raise
    except Exception as e:
        log.error(f"❌ Gabim events: {e}")
        raise

# ── MAIN ──
if __name__ == "__main__":
    print("=" * 50)
    print("   MIGRIMI SQLite → MongoDB")
    print("   UEFA Euro 2024 — Vullnet Sherifi")
    print("=" * 50)
    log.info("=== FILLOI MIGRIMI ===")

    try:
        conn = get_sqlite()
        cursor = conn.cursor()
        db = get_mongo()

        migrate_teams(cursor, db)
        migrate_matches(cursor, db)
        migrate_players(cursor, db)
        migrate_events(cursor, db)

        print("\n📊 Statusi final në MongoDB:")
        for col in ["teams", "matches", "players", "events"]:
            count = db[col].count_documents({})
            print(f"  {col}: {count} dokumente")
            log.info(f"  {col}: {count} dokumente")

        print("\n🎉 Migrimi u kompletua me sukses!")
        log.info("=== MIGRIMI U KOMPLETUA ===")

    except Exception as e:
        print(f"\n❌ MIGRIMI DËSHTOI: {e}")
        log.error(f"=== MIGRIMI DËSHTOI: {e} ===")
    finally:
        conn.close()
        log.info("Lidhja SQLite u mbyll.")