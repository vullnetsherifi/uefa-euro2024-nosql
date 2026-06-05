# UEFA Euro 2024 — NoSQL Analytics Project

**Studenti:** Vullnet Sherifi (131791)  
**Lënda:** NoSQL Databases — SEEU Spring 2025/26  
**Profesori:** Benjamin Besimi  

---

## Përshkrimi i Projektit

Ky projekt migron të dhëna futbolli nga **UEFA Euro 2024** (StatsBomb Open Data)
nga një databazë relacionale **SQLite** në **MongoDB Atlas** (NoSQL),
duke aplikuar transformime të derivuara dhe duke validuar rezultatin end-to-end.

---

## Struktura e Projektit

football-analytics/
├── open-data/                  # StatsBomb dataset (git clone)
├── football_euro2024.db        # SQLite databaza relacionale
├── create_sqlite.py            # Krijon SQLite nga JSON
├── migrate_sql_to_mongo.py     # Migron SQLite → MongoDB me transformime
├── validation.py               # Krahason SQLite vs MongoDB
├── analysis.py                 # Queries dhe analiza
├── visualizations.py           # Grafikët bazë
├── visualizations2.py          # Grafikët e avancuar
├── visualizations3.py          # Grafikët e rinj
├── er_diagram.py               # ER Diagram i SQLite
├── nosql_comparison.py         # Krahasimi MongoDB vs Redis vs Cassandra
├── migration.log               # Log automatik i migrimit
└── README.md                   # Ky dokument

---

## Kërkesat

- Python 3.8+
- MongoDB Atlas llogari falas (free tier)

### Instalo libraritë:
pip install pymongo pandas matplotlib numpy

### Shkarko dataset-in:
git clone https://github.com/statsbomb/open-data.git

---

## Si të Ekzekutohet — Hap pas Hapi

### Hapi 1 — Krijo SQLite databazën relacionale:
python create_sqlite.py
Krijon football_euro2024.db me 4 tabela dhe 188,594 rekorde.

### Hapi 2 — Migro në MongoDB:
python migrate_sql_to_mongo.py
Migron të dhënat me transformime të derivuara. Gjeneron migration.log.

### Hapi 3 — Valido të dhënat:
python validation.py
Krahason SQLite vs MongoDB. Duhet të shohësh 11/11 PASS.

### Hapi 4 — Analiza:
python analysis.py

### Hapi 5 — Grafikët:
python visualizations.py
python visualizations2.py
python visualizations3.py

### Hapi 6 — ER Diagram:
python er_diagram.py

### Hapi 7 — Krahasimi NoSQL:
python nosql_comparison.py

---

## Dataset

Burimi: StatsBomb Open Data
Lloji: JSON
Turne: UEFA Euro 2024
Rekorde: 187,924 evente
Link: https://github.com/statsbomb/open-data

---

## Databazat e Përdorura

SQLite — Relacionale (SQL) — Burimi i të dhënave
MongoDB Atlas — NoSQL Document — Targeti i migrimit

---

## Fushat e Derivuara gjatë Migrimit

total_goals        — matches — home_score + away_score
result             — matches — home_win / away_win / draw
goal_difference    — matches — abs(home - away)
cards_in_match     — matches — COUNT kartona për ndeshje
shot_efficiency    — players — (gola / goditje) x 100
performance_score  — players — gola×10 + driblings×2 + pasime×0.5
accurate_passes    — players — pasime pa outcome negativ
shots_on_target    — players — goditje të kursyera nga portieri
goalkeeper_saves   — players — Goal Keeper events total

---

## Rezultatet Kryesore

- Ekipi me më shumë gola: Spain (15 gola)
- Lojtari me më shumë gola: Bernardo Silva (3 gola)
- Ndeshja me më shumë gola: Germany 5-1 Scotland (6 gola)
- Portieri më i mirë: Giorgi Mamardashvili — 13 pritje
- Ekipi me më shumë clean sheets: France (4)
- Validation: 11/11 PASS

---

## Validation Results

teams:   SQL=24  | MongoDB=24  | PASS
matches: SQL=51  | MongoDB=51  | PASS
players: SQL=495 | MongoDB=495 | PASS
events:  SQL=187924 | MongoDB=187924 | PASS
Total goals: 117 | PASS
Top scorer team: Spain | PASS
Top shooter: Cristiano Ronaldo | PASS