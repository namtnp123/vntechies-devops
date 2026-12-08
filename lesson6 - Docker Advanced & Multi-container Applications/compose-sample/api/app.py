import os
import psycopg2
import redis
from flask import Flask, jsonify

app = Flask(__name__)
cache = redis.Redis(host=os.environ["REDIS_HOST"], port=6379, decode_responses=True)


def db():
    return psycopg2.connect(
        host=os.environ["DB_HOST"],
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
    )


with db() as conn, conn.cursor() as cur:
    cur.execute("CREATE TABLE IF NOT EXISTS visits (id SERIAL PRIMARY KEY, at TIMESTAMP DEFAULT now())")


@app.route("/api/health")
def health():
    return jsonify(status="ok")


@app.route("/api/visit")
def visit():
    count = cache.incr("hits")  # fast counter in Redis
    with db() as conn, conn.cursor() as cur:  # durable log in Postgres
        cur.execute("INSERT INTO visits DEFAULT VALUES")
        cur.execute("SELECT count(*) FROM visits")
        total = cur.fetchone()[0]
    return jsonify(redis_hits=count, postgres_rows=total)
