import sqlite3
import pandas as pd
from database import get_connection

def _query(sql, params=()):
    conn = get_connection()
    df = pd.read_sql_query(sql, conn, params=params)
    conn.close()
    return df

# ── KPIs ───────────────────────────────────────────────────────────────────────

def get_kpis():
    row = _query("""
    SELECT
        (SELECT COUNT(*) FROM users)    AS total_users,
        (SELECT COUNT(*) FROM posts)    AS total_posts,
        (SELECT COUNT(*) FROM likes)    AS total_likes,
        (SELECT COUNT(*) FROM comments) AS total_comments,
        (SELECT COUNT(*) FROM shares)   AS total_shares
    """).iloc[0]

    avg_eng = _query("""
    SELECT AVG((COALESCE(l.likes,0) + COALESCE(c.comments,0) + COALESCE(s.shares,0)) * 100.0 /
               NULLIF(u.followers, 0)) AS avg_engagement
    FROM posts p
    JOIN users u ON p.user_id = u.id
    LEFT JOIN (SELECT post_id, COUNT(*) likes    FROM likes    GROUP BY post_id) l ON l.post_id = p.id
    LEFT JOIN (SELECT post_id, COUNT(*) comments FROM comments GROUP BY post_id) c ON c.post_id = p.id
    LEFT JOIN (SELECT post_id, COUNT(*) shares   FROM shares   GROUP BY post_id) s ON s.post_id = p.id
    """).iloc[0]["avg_engagement"] or 0

    return {**row.to_dict(), "avg_engagement": round(avg_eng, 2)}

# ── Feed Table ─────────────────────────────────────────────────────────────────

def get_feed(user=None, hashtag=None, category=None, date_from=None, date_to=None):
    conditions, params = ["1=1"], []
    if user and user != "All":
        conditions.append("u.username = ?"); params.append(user)
    if hashtag and hashtag != "All":
        conditions.append("h.tag = ?"); params.append(hashtag)
    if category and category != "All":
        conditions.append("p.category = ?"); params.append(category)
    if date_from:
        conditions.append("DATE(p.created_at) >= ?"); params.append(str(date_from))
    if date_to:
        conditions.append("DATE(p.created_at) <= ?"); params.append(str(date_to))

    return _query(f"""
    SELECT p.id, u.username, p.content, p.category, p.hashtags,
           COUNT(DISTINCT l.id) AS likes,
           COUNT(DISTINCT c.id) AS comments,
           COUNT(DISTINCT s.id) AS shares,
           ROUND((COUNT(DISTINCT l.id) + COUNT(DISTINCT c.id)*2 + COUNT(DISTINCT s.id)*3) * 100.0
                 / NULLIF(u.followers, 1), 2) AS eng_rate,
           DATE(p.created_at) AS date
    FROM posts p
    JOIN users u ON p.user_id = u.id
    LEFT JOIN hashtags h ON h.post_id = p.id
    LEFT JOIN likes    l ON l.post_id = p.id
    LEFT JOIN comments c ON c.post_id = p.id
    LEFT JOIN shares   s ON s.post_id = p.id
    WHERE {" AND ".join(conditions)}
    GROUP BY p.id ORDER BY p.created_at DESC LIMIT 300
    """, params)

# ── Chart Queries ──────────────────────────────────────────────────────────────

def get_top_liked_posts(n=10):
    return _query(f"""
    SELECT p.content AS post, u.username,
           COUNT(DISTINCT l.id) AS likes,
           COUNT(DISTINCT c.id) AS comments,
           COUNT(DISTINCT s.id) AS shares
    FROM posts p
    JOIN users u ON p.user_id = u.id
    LEFT JOIN likes    l ON l.post_id = p.id
    LEFT JOIN comments c ON c.post_id = p.id
    LEFT JOIN shares   s ON s.post_id = p.id
    GROUP BY p.id ORDER BY likes DESC LIMIT {n}
    """)

def get_most_active_users(n=10):
    return _query(f"""
    SELECT u.username, u.followers,
           COUNT(DISTINCT p.id)  AS posts,
           SUM(COALESCE(lc.likes,0))     AS likes,
           SUM(COALESCE(cc.comments,0))  AS comments,
           SUM(COALESCE(sc.shares,0))    AS shares
    FROM users u
    LEFT JOIN posts p ON p.user_id = u.id
    LEFT JOIN (SELECT post_id, COUNT(*) likes    FROM likes    GROUP BY post_id) lc ON lc.post_id = p.id
    LEFT JOIN (SELECT post_id, COUNT(*) comments FROM comments GROUP BY post_id) cc ON cc.post_id = p.id
    LEFT JOIN (SELECT post_id, COUNT(*) shares   FROM shares   GROUP BY post_id) sc ON sc.post_id = p.id
    GROUP BY u.id ORDER BY posts DESC LIMIT {n}
    """)

def get_trending_hashtags(n=20):
    return _query(f"""
    SELECT tag, COUNT(*) AS count
    FROM hashtags GROUP BY tag ORDER BY count DESC LIMIT {n}
    """)

def get_engagement_by_category():
    return _query("""
    SELECT p.category,
           COUNT(DISTINCT p.id)  AS posts,
           COUNT(DISTINCT l.id)  AS likes,
           COUNT(DISTINCT c.id)  AS comments,
           COUNT(DISTINCT s.id)  AS shares,
           ROUND(AVG(COUNT(DISTINCT l.id)) OVER (PARTITION BY p.category), 1) AS avg_likes
    FROM posts p
    LEFT JOIN likes    l ON l.post_id = p.id
    LEFT JOIN comments c ON c.post_id = p.id
    LEFT JOIN shares   s ON s.post_id = p.id
    GROUP BY p.category ORDER BY likes DESC
    """)

def get_engagement_over_time():
    return _query("""
    SELECT strftime('%Y-%m', p.created_at) AS month,
           COUNT(DISTINCT p.id)  AS posts,
           COUNT(DISTINCT l.id)  AS likes,
           COUNT(DISTINCT c.id)  AS comments,
           COUNT(DISTINCT s.id)  AS shares
    FROM posts p
    LEFT JOIN likes    l ON l.post_id = p.id
    LEFT JOIN comments c ON c.post_id = p.id
    LEFT JOIN shares   s ON s.post_id = p.id
    GROUP BY month ORDER BY month
    """)

def get_post_heatmap():
    """Returns post count by day-of-week and hour."""
    return _query("""
    SELECT
        CAST(strftime('%w', created_at) AS INTEGER) AS dow,
        CAST(strftime('%H', created_at) AS INTEGER) AS hour,
        COUNT(*) AS count
    FROM posts GROUP BY dow, hour
    """)

def get_top_users_by_engagement():
    return _query("""
    SELECT u.username, u.followers,
           ROUND(SUM(COALESCE(lc.likes,0) + COALESCE(cc.comments,0)*2 + COALESCE(sc.shares,0)*3)
                 * 100.0 / NULLIF(u.followers, 1), 2) AS eng_rate,
           SUM(COALESCE(lc.likes,0))    AS total_likes,
           SUM(COALESCE(cc.comments,0)) AS total_comments,
           SUM(COALESCE(sc.shares,0))   AS total_shares
    FROM users u
    LEFT JOIN posts p ON p.user_id = u.id
    LEFT JOIN (SELECT post_id, COUNT(*) likes    FROM likes    GROUP BY post_id) lc ON lc.post_id = p.id
    LEFT JOIN (SELECT post_id, COUNT(*) comments FROM comments GROUP BY post_id) cc ON cc.post_id = p.id
    LEFT JOIN (SELECT post_id, COUNT(*) shares   FROM shares   GROUP BY post_id) sc ON sc.post_id = p.id
    GROUP BY u.id ORDER BY eng_rate DESC LIMIT 10
    """)

def get_category_radar(username):
    return _query("""
    SELECT p.category,
           COUNT(DISTINCT l.id) AS likes,
           COUNT(DISTINCT c.id) AS comments,
           COUNT(DISTINCT s.id) AS shares
    FROM posts p
    JOIN users u ON p.user_id = u.id
    LEFT JOIN likes    l ON l.post_id = p.id
    LEFT JOIN comments c ON c.post_id = p.id
    LEFT JOIN shares   s ON s.post_id = p.id
    WHERE u.username = ?
    GROUP BY p.category
    """, (username,))

def get_daily_trend(days=30):
    return _query(f"""
    SELECT DATE(p.created_at) AS day,
           COUNT(DISTINCT p.id)  AS posts,
           COUNT(DISTINCT l.id)  AS likes,
           COUNT(DISTINCT s.id)  AS shares
    FROM posts p
    LEFT JOIN likes  l ON l.post_id = p.id
    LEFT JOIN shares s ON s.post_id = p.id
    WHERE DATE(p.created_at) >= DATE('now', '-{days} days')
    GROUP BY day ORDER BY day
    """)

# ── Filter Options ─────────────────────────────────────────────────────────────

def get_usernames():
    return ["All"] + _query("SELECT username FROM users ORDER BY username")["username"].tolist()

def get_hashtag_list():
    return ["All"] + _query("SELECT DISTINCT tag FROM hashtags ORDER BY tag")["tag"].tolist()

def get_categories():
    return ["All"] + _query("SELECT DISTINCT category FROM posts ORDER BY category")["category"].tolist()

# ── ML Data ────────────────────────────────────────────────────────────────────

def get_ml_training_data():
    return _query("""
    SELECT
        LENGTH(p.content) AS post_length,
        (LENGTH(p.hashtags) - LENGTH(REPLACE(p.hashtags,',','')) + 1) AS hashtag_count,
        COALESCE(lc.likes, 0)    AS likes,
        COALESCE(cc.comments, 0) AS comments,
        COALESCE(sc.shares, 0)   AS shares,
        u.followers,
        CAST(strftime('%H', p.created_at) AS INTEGER) AS post_hour,
        CAST(strftime('%w', p.created_at) AS INTEGER) AS post_dow
    FROM posts p
    JOIN users u ON p.user_id = u.id
    LEFT JOIN (SELECT post_id, COUNT(*) likes    FROM likes    GROUP BY post_id) lc ON lc.post_id = p.id
    LEFT JOIN (SELECT post_id, COUNT(*) comments FROM comments GROUP BY post_id) cc ON cc.post_id = p.id
    LEFT JOIN (SELECT post_id, COUNT(*) shares   FROM shares   GROUP BY post_id) sc ON sc.post_id = p.id
    """)
