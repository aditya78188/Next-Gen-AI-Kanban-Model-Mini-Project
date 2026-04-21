import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
from datetime import datetime
import re

# Thread-safe database
_thread_db = None

@st.cache_resource
def init_db():
    global _thread_db
    _thread_db = sqlite3.connect('kanban.db', check_same_thread=False)
    _thread_db.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            status TEXT DEFAULT 'todo',
            priority TEXT DEFAULT 'medium',
            created_at TEXT,
            updated_at TEXT
        )
    ''')
    _thread_db.commit()
    return _thread_db

db = init_db()
st.set_page_config(page_title="🚀 AI Kanban", layout="wide")
st.title("🚀 Next-Gen AI Kanban Board 🧠")

# === ULTRA-SMART AI PRIORITY DETECTION ===
def smart_task(text):
    text = text.strip()
    if not text: 
        return None
    
    text_lower = text.lower()
    
    # 🧠 ENHANCED PRIORITY KEYWORDS (Much more comprehensive!)
    priority_keywords = {
        'urgent': [
            'urgent', 'asap', 'now', 'critical', 'emergency', 'immediately', 
            'today', 'stat', 'rush', 'priority 1', 'p1', 'blocker', 'hotfix'
        ],
        'high': [
            'bug', 'fix', 'error', 'issue', 'problem', 'important', 'priority',
            'high priority', 'p2', 'breaking', 'crash', 'urgent fix', 'hot',
            'must', 'need', 'required', 'deadline'
        ],
        'low': [
            'nice to have', 'later', 'optional', 'research', 'explore', 
            'investigate', 'maybe', 'low priority', 'p4', 'p5'
        ]
    }
    
    # 🔍 SMART DETECTION LOGIC
    priority = 'medium'  # Default
    
    # Check URGENT first (strongest match)
    for keyword in priority_keywords['urgent']:
        if re.search(r'\b' + re.escape(keyword) + r'\b', text_lower):
            priority = 'urgent'
            break
    else:
        # Check HIGH
        for keyword in priority_keywords['high']:
            if re.search(r'\b' + re.escape(keyword) + r'\b', text_lower):
                priority = 'high'
                break
        else:
            # Check LOW
            for keyword in priority_keywords['low']:
                if re.search(r'\b' + re.escape(keyword) + r'\b', text_lower):
                    priority = 'low'
                    break
    
    # 📝 Smart title generation
    title = text[:60] + "..." if len(text) > 60 else text
    
    return {
        "title": title, 
        "description": text, 
        "status": "todo", 
        "priority": priority, 
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    }

# === SAFE TASK OPERATIONS ===
def get_tasks():
    try:
        cursor = db.execute('SELECT * FROM tasks ORDER BY created_at DESC')
        columns = [col[0] for col in cursor.description]
        rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
        return pd.DataFrame(rows) if rows else pd.DataFrame()
    except:
        return pd.DataFrame()

def update_task_status(task_id, new_status):
    db.execute('UPDATE tasks SET status = ?, updated_at = ? WHERE id = ?', 
              (new_status, datetime.now().isoformat(), task_id))
    db.commit()

def delete_task(task_id):
    db.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
    db.commit()

tasks_df = get_tasks()

# === KANBAN BOARD ===
st.header("📋 Smart AI Task Management")
col1, col2, col3, col4 = st.columns(4)

status_columns = {
    'todo': (col1, '📋 To Do'), 
    'in_progress': (col2, '⚡ In Progress'),
    'review': (col3, '🔍 Review'), 
    'done': (col4, '✅ Done')
}

status_transitions = {
    'todo': {'prev': None, 'next': 'in_progress'},
    'in_progress': {'prev': 'todo', 'next': 'review'},
    'review': {'prev': 'in_progress', 'next': 'done'},
    'done': {'prev': 'review', 'next': None}
}

for status, (column, title) in status_columns.items():
    with column:
        st.subheader(f"**{title}**")
        
        if tasks_df.empty:
            status_tasks = pd.DataFrame()
        else:
            status_tasks = tasks_df[tasks_df['status'] == status]
        
        st.caption(f"**{len(status_tasks)}** tasks")
        
        for _, task in status_tasks.iterrows():
            task_id = task['id']
            with st.container(border=True):
                st.markdown(f"**{task['title']}**")
                if pd.notna(task['description']) and task['description']:
                    st.caption(task['description'])
                
                prio_emoji = {'urgent': '🔴', 'high': '🟡', 'medium': '🟢', 'low': '🔵'}
                st.caption(f"{prio_emoji.get(task['priority'], '⚪')} **{task['priority'].title()}** • {task['created_at'][:10]}")
                
                cols = st.columns(4)
                
                prev_status = status_transitions[status]['prev']
                if prev_status:
                    if cols[0].button("⬅️", key=f"prev_{status}_{task_id}"):
                        update_task_status(task_id, prev_status)
                        st.rerun()
                else:
                    cols[0].empty()
                
                next_status = status_transitions[status]['next']
                if next_status:
                    if cols[1].button("➡️", key=f"next_{status}_{task_id}"):
                        update_task_status(task_id, next_status)
                        st.rerun()
                else:
                    cols[1].empty()
                
                if cols[2].button("🔄", key=f"restart_{task_id}"):
                    update_task_status(task_id, 'todo')
                    st.rerun()
                
                if cols[3].button("🗑️", key=f"del_{task_id}"):
                    delete_task(task_id)
                    st.rerun()

# === ENHANCED NEW TASK FORM ===
st.markdown("---")
st.header("➕ Add New Task")

col_mode, col_test = st.columns([1, 1])
with col_mode:
    mode = st.radio("Mode:", ["✨ Smart AI", "✏️ Manual"], horizontal=True)

with col_test:
    if st.button("🧠 Test AI", type="secondary"):
        st.session_state.test_ai = True

# AI MODE - With live preview!
if mode == "✨ Smart AI":
    task_input = st.text_area(
        "🧠 Enter task description (AI auto-detects priority):",
        placeholder="Try: 'Fix login bug ASAP' | 'Research competitors later' | 'Design homepage'",
        height=100
    )
    
    # LIVE PREVIEW
    if task_input:
        preview_task = smart_task(task_input)
        if preview_task:
            col1, col2 = st.columns([3, 1])
            with col1:
                st.success(f"**Detected: {preview_task['priority'].title()}** priority")
                st.caption(f"Title: {preview_task['title']}")
            with col2:
                prio_emoji = {'urgent': '🔴', 'high': '🟡', 'medium': '🟢', 'low': '🔵'}
                st.markdown(f"### {prio_emoji[preview_task['priority']]} {preview_task['priority'].title()}")
    
    if st.button("✨ **CREATE AI TASK**", type="primary", use_container_width=True) and task_input:
        new_task = smart_task(task_input)
        if new_task:
            db.execute('''
                INSERT INTO tasks (title, description, status, priority, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', tuple(new_task.values()))
            db.commit()
            st.balloons()
            st.success(f"✅ **{new_task['priority'].title()}** priority task created!")
            st.rerun()

else:
    col1, col2 = st.columns(2)
    with col1:
        title = st.text_input("Title:", placeholder="Enter task title")
    with col2:
        priority = st.selectbox("Priority:", ['low', 'medium', 'high', 'urgent'])
    
    description = st.text_area("Description:", height=60)
    
    if st.button("➕ **ADD TASK**", type="primary", use_container_width=True) and title:
        db.execute('''
            INSERT INTO tasks (title, description, status, priority, created_at, updated_at)
            VALUES (?, ?, 'todo', ?, ?, ?)
        ''', (title, description, priority, datetime.now().isoformat(), datetime.now().isoformat()))
        db.commit()
        st.success("✅ Task added!")
        st.rerun()

# === ANALYTICS ===
st.markdown("---")
if st.checkbox("📊 Analytics"):
    if not tasks_df.empty:
        col1, col2, col3 = st.columns(3)
        with col1:
            fig = px.pie(values=tasks_df['status'].value_counts(), 
                        names=tasks_df['status'].value_counts().index,
                        title="Status")
            st.plotly_chart(fig, use_container_width=True)
        with col2:
            fig = px.bar(x=tasks_df['priority'].value_counts().index,
                        y=tasks_df['priority'].value_counts().values,
                        title="Priority")
            st.plotly_chart(fig, use_container_width=True)
        with col3:
            st.metric("Total", len(tasks_df))
            st.metric("Urgent", len(tasks_df[tasks_df['priority']=='urgent']))
            st.metric("Done", len(tasks_df[tasks_df['status']=='done']))
    else:
        st.info("📭 Add tasks!")

# === SIDEBAR ===
st.sidebar.title("🧠 AI Priority Guide")
st.sidebar.markdown("""
**🔴 URGENT** detects: `urgent`, `asap`, `now`, `critical`, `today`, `stat`,`etc...`

**🟡 HIGH** detects: `bug`, `fix`, `error`, `important`, `must`, `deadline`,`etc...`

**🟢 MEDIUM** (default)

**🔵 LOW** detects: `nice to have`, `later`, `optional`, `research`, `etc...`
""")

if st.sidebar.button("🗑️ Clear All"):
    db.execute('DELETE FROM tasks')
    db.commit()
    st.rerun()