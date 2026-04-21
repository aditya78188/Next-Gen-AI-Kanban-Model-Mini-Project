import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Any

class KanbanDatabase:
    def __init__(self, db_path: str = "kanban.db"):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                status TEXT CHECK(status IN ('todo', 'in_progress', 'review', 'done')),
                priority TEXT CHECK(priority IN ('low', 'medium', 'high', 'urgent')),
                assignee TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ai_tags TEXT,
                ai_summary TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def create_task(self, task_data: Dict[str, Any]) -> int:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO tasks (title, description, status, priority, assignee, ai_tags, ai_summary)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            task_data['title'],
            task_data.get('description', ''),
            task_data.get('status', 'todo'),
            task_data.get('priority', 'medium'),
            task_data.get('assignee', ''),
            json.dumps(task_data.get('ai_tags', [])),
            task_data.get('ai_summary', '')
        ))
        
        task_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return task_id
    
    def get_tasks(self, status: str = None) -> List[Dict[str, Any]]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if status:
            cursor.execute('SELECT * FROM tasks WHERE status = ? ORDER BY priority DESC, created_at', (status,))
        else:
            cursor.execute('SELECT * FROM tasks ORDER BY priority DESC, created_at')
        
        rows = cursor.fetchall()
        columns = [description[0] for description in cursor.description]
        conn.close()
        
        tasks = []
        for row in rows:
            task = dict(zip(columns, row))
            task['ai_tags'] = json.loads(task['ai_tags']) if task['ai_tags'] else []
            tasks.append(task)
        
        return tasks
    
    def update_task(self, task_id: int, updates: Dict[str, Any]):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        set_clause = ', '.join([f"{k} = ?" for k in updates.keys()])
        values = list(updates.values()) + [task_id]
        
        cursor.execute(f'''
            UPDATE tasks 
            SET {set_clause}, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', values)
        
        conn.commit()
        conn.close()
    
    def delete_task(self, task_id: int):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
        conn.commit()
        conn.close()