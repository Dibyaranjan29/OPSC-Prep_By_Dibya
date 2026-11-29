
import os
from contextlib import closing

import certifi
import streamlit as st
from mysql.connector import pooling
from dotenv import load_dotenv

load_dotenv()


@st.cache_resource
def get_pool():
    host = os.getenv("DB_HOST", "localhost")

    config = {
        "host": host,
        "port": int(os.getenv("DB_PORT", "3306")),
        "database": os.getenv("DB_NAME", "opsc_prep"),
        "user": os.environ["DB_USER"],
        "password": os.environ["DB_PASSWORD"],
        "connection_timeout": 15
    }

    if host not in ("localhost", "127.0.0.1"):
        config.update({
            "ssl_disabled": False,
            "ssl_ca": certifi.where(),
            "ssl_verify_cert": True,
            "ssl_verify_identity": True
        })

    return pooling.MySQLConnectionPool(
        pool_name="opsc_pool",
        pool_size=2,
        pool_reset_session=True,
        **config
    )


def connect():
    return get_pool().get_connection()


@st.cache_data(ttl=1800, max_entries=512, show_spinner=False)
def read(sql, *args):
    with closing(connect()) as conn, closing(
        conn.cursor(dictionary=True)
    ) as cur:
        cur.execute(sql.replace("?", "%s"), args)
        return cur.fetchall()


def write(sql, *args):
    bulk(sql, [args])


def bulk(sql, rows):
    with closing(connect()) as conn, closing(
        conn.cursor()
    ) as cur:
        try:
            cur.executemany(
                sql.replace("?", "%s"), rows
            )
            conn.commit()
        except Exception:
            conn.rollback()
            raise

    # Refresh cached data after successful changes
    read.clear()
