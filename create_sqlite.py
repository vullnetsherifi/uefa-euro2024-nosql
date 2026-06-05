import sqlite3
import json
import os

# Krijo databazën SQLite
conn = sqlite3.connect("football_euro2024.db")
cursor = conn.cursor()

# ── Krijo tabelat ──
cursor.executescript("""
    DROP TABLE IF EXISTS events;
    DROP TABLE IF EXISTS players;
    DROP TABLE IF EXISTS matches;
    DROP TABLE IF EXISTS teams;

    CREATE TABLE teams (
        team_id     INTEGER PRIMARY KEY,
        team_name   TEXT NOT NULL UNIQUE
    );

    CREATE TABLE matches (
        match_id        INTEGER PRIMARY KEY,
        match_date      TEXT NOT NULL,
        stage           TEXT NOT NULL,
        home_team_id    INTEGER NOT NULL,
        away_team_id    INTEGER NOT NULL,
        home_score      INTEGER NOT NULL CHECK(home_score >= 0),
        away_score      INTEGER NOT NULL CHECK(away_score >= 0),
        FOREIGN KEY (home_team_id) REFERENCES teams(team_id),
        FOREIGN KEY (away_team_id) REFERENCES teams(team_id)
    );

    CREATE TABLE players (
        player_id   INTEGER PRIMARY KEY,
        player_name TEXT NOT NULL,
        team_id     INTEGER NOT NULL,
        FOREIGN KEY (team_id) REFERENCES teams(team_id)
    );

    CREATE TABLE events (
        event_id    TEXT PRIMARY KEY,
        match_id    INTEGER NOT NULL,
        player_id   INTEGER,
        team_id     INTEGER NOT NULL,
        event_type  TEXT NOT NULL,
        minute      INTEGER NOT NULL,
        outcome     TEXT,
        FOREIGN KEY (match_id) REFERENCES matches(match_id),
        FOREIGN KEY (team_id)  REFERENCES teams(team_id)
    );
""")

BASE_PATH = "open-data/data"

# ── Ngarko matches ──
print("Duke ngarkuar matches...")
with open(f"{BASE_PATH}/matches/55/282.json", encoding="utf-8") as f:
    matches = json.load(f)

teams_dict = {}

for m in matches:
    # Regjistro ekipet
    for team_id, team_name in [
        (m["home_team"]["home_team_id"], m["home_team"]["home_team_name"]),
        (m["away_team"]["away_team_id"], m["away_team"]["away_team_name"])
    ]:
        if team_id not in teams_dict:
            teams_dict[team_id] = team_name
            cursor.execute("INSERT OR IGNORE INTO teams VALUES (?,?)", (team_id, team_name))

    # Regjistro ndeshjen
    cursor.execute("INSERT OR IGNORE INTO matches VALUES (?,?,?,?,?,?,?)", (
        m["match_id"],
        m["match_date"],
        m["competition_stage"]["name"],
        m["home_team"]["home_team_id"],
        m["away_team"]["away_team_id"],
        m["home_score"],
        m["away_score"]
    ))

print(f"✅ {len(matches)} ndeshje dhe {len(teams_dict)} ekipe u futën!")

# ── Ngarko events dhe players ──
print("Duke ngarkuar events dhe players (pak minuta)...")
players_dict = {}
event_count = 0

for m in matches:
    mid = m["match_id"]
    fpath = f"{BASE_PATH}/events/{mid}.json"
    if not os.path.exists(fpath):
        continue
    with open(fpath, encoding="utf-8") as f:
        evs = json.load(f)
    for e in evs:
        # Players
        player_id = None
        if "player" in e and e["player"]:
            player_id = e["player"]["id"]
            if player_id not in players_dict:
                team_id = e["team"]["id"]
                players_dict[player_id] = e["player"]["name"]
                cursor.execute("INSERT OR IGNORE INTO players VALUES (?,?,?)",
                    (player_id, e["player"]["name"], team_id))

        # Events
        outcome = None
        etype = e["type"]["name"]
        if etype == "Shot" and "shot" in e:
            outcome = e["shot"]["outcome"]["name"]
        elif etype == "Dribble" and "dribble" in e:
            outcome = e["dribble"]["outcome"]["name"]

        cursor.execute("INSERT OR IGNORE INTO events VALUES (?,?,?,?,?,?,?)", (
            e["id"],
            mid,
            player_id,
            e["team"]["id"],
            etype,
            e["minute"],
            outcome
        ))
        event_count += 1

conn.commit()
print(f"✅ {len(players_dict)} lojtarë u futën!")
print(f"✅ {event_count} evente u futën!")
print("\n📊 Statistikat finale:")
for table in ["teams", "matches", "players", "events"]:
    count = cursor.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f"  {table}: {count} rekorde")

conn.close()
print("\n🎉 SQLite u krijua me sukses: football_euro2024.db")