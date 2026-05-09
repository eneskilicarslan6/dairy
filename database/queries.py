import sqlite3
import hashlib
import os
from datetime import datetime
from database.db_manager import get_connection

def hash_password(password, salt=None):
    if salt is None:
        salt = os.urandom(32)
    key = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
    return salt + key

def register_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        pwd_hash = hash_password(password)
        cursor.execute('INSERT INTO users (username, password_hash) VALUES (?, ?)', (username, pwd_hash))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def login_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id, password_hash FROM users WHERE username = ?', (username,))
    row = cursor.fetchone()
    conn.close()
    if row:
        stored_hash = row[1]
        salt = stored_hash[:32]
        key = stored_hash[32:]
        new_key = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
        if key == new_key:
            return row[0]
    return None

def create_diary(user_id, title):
    conn = get_connection()
    cursor = conn.cursor()
    date_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    cursor.execute('INSERT INTO diaries (user_id, title, content, created_date) VALUES (?, ?, ?, ?)', (user_id, title, "", date_str))
    conn.commit()
    conn.close()

def get_diaries(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id, title, created_date FROM diaries WHERE user_id = ? ORDER BY id DESC', (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_diary_content(diary_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT content FROM diaries WHERE id = ?', (diary_id,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else ""

def update_diary_content(diary_id, content):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE diaries SET content = ? WHERE id = ?', (content, diary_id))
    conn.commit()
    conn.close()

def delete_diary(diary_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM diaries WHERE id = ?', (diary_id,))
    conn.commit()
    conn.close()

def update_diary_title(diary_id, title):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE diaries SET title = ? WHERE id = ?', (title, diary_id))
    conn.commit()
    conn.close()

def append_to_todays_diary(user_id, text_to_append):
    conn = get_connection()
    cursor = conn.cursor()
    date_str = datetime.now().strftime("%Y-%m-%d")
    
    # Bugünün günlüğünü bul
    cursor.execute('SELECT id, content FROM diaries WHERE user_id = ? AND created_date LIKE ? ORDER BY id DESC LIMIT 1', (user_id, f"{date_str}%"))
    row = cursor.fetchone()
    
    if row:
        did, content = row
        new_content = content + "\n\n" + text_to_append if content else text_to_append
        cursor.execute('UPDATE diaries SET content = ? WHERE id = ?', (new_content, did))
    else:
        title = f"{date_str} Günlüğü"
        cursor.execute('INSERT INTO diaries (user_id, title, content, created_date) VALUES (?, ?, ?, ?)', (user_id, title, text_to_append, datetime.now().strftime("%Y-%m-%d %H:%M")))
    
    conn.commit()
    conn.close()

def get_todays_diary_text(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    date_str = datetime.now().strftime("%Y-%m-%d")
    cursor.execute('SELECT content FROM diaries WHERE user_id = ? AND created_date LIKE ? ORDER BY id DESC LIMIT 1', (user_id, f"{date_str}%"))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row and row[0] else ""

def insert_activity(user_id, activity_text, category, ai_comment, productivity_score):
    conn = get_connection()
    cursor = conn.cursor()
    date_str = datetime.now().strftime("%Y-%m-%d")
    
    cursor.execute('''
        INSERT INTO activities (user_id, date, activity_text, category, ai_comment, productivity_score)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (user_id, date_str, activity_text, category, ai_comment, productivity_score))
    
    conn.commit()
    conn.close()

def get_todays_activities(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    date_str = datetime.now().strftime("%Y-%m-%d")
    
    cursor.execute('SELECT activity_text, category, ai_comment, productivity_score FROM activities WHERE date = ? AND user_id = ?', (date_str, user_id))
    rows = cursor.fetchall()
    conn.close()
    return rows

def insert_daily_report(user_id, report_text):
    conn = get_connection()
    cursor = conn.cursor()
    date_str = datetime.now().strftime("%Y-%m-%d")
    
    cursor.execute('INSERT INTO daily_reports (user_id, date, report_text) VALUES (?, ?, ?)', (user_id, date_str, report_text))
    conn.commit()
    conn.close()

def get_last_7_days_scores(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT date, AVG(productivity_score) as avg_score 
        FROM activities 
        WHERE user_id = ?
        GROUP BY date 
        ORDER BY date DESC 
        LIMIT 7
    ''', (user_id,))
    rows = cursor.fetchall()
    conn.close()
    
    rows.reverse()
    dates = [row[0] for row in rows]
    scores = [round(row[1], 1) for row in rows]
    return dates, scores
