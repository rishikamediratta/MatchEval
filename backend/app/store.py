import json, sqlite3, uuid
from pathlib import Path
from datetime import datetime, timezone
DB=Path(__file__).parents[2]/'data'/'matcheval.db'
def connection():
 DB.parent.mkdir(exist_ok=True); c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
 c.execute('CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, strategy TEXT, created_at TEXT, status TEXT, payload TEXT)'); return c
def save(strategy, payload):
 rid=str(uuid.uuid4()); created=datetime.now(timezone.utc).isoformat(); c=connection(); c.execute('INSERT INTO runs VALUES (?,?,?,?,?)',(rid,strategy,created,'completed',json.dumps(payload))); c.commit(); c.close(); return rid,created
def list_runs():
 c=connection(); rows=c.execute('SELECT * FROM runs ORDER BY created_at DESC').fetchall(); c.close(); return rows
def get_run(run_id):
 c=connection(); row=c.execute('SELECT * FROM runs WHERE id=?',(run_id,)).fetchone(); c.close(); return row
