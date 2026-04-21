import openai
import os
from dotenv import load_dotenv
from typing import List, Dict, Any

load_dotenv()

class AIKanbanEngine:
    def __init__(self):
        self.client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    def generate_task_suggestions(self, input_text: str) -> Dict[str, Any]:
        """Generate smart task suggestions from natural language"""
        prompt = f"""
        Analyze this input and create a kanban task:
        "{input_text}"
        
        Respond in JSON format with:
        {{
            "title": "short task title",
            "description": "detailed description",
            "priority": "low|medium|high|urgent",
            "status": "todo|in_progress|review|done",
            "tags": ["tag1", "tag2"],
            "summary": "AI generated summary"
        }}
        """
        
        response = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )
        
        try:
            # Extract JSON from response
            content = response.choices[0].message.content
            import json
            return json.loads(content)
        except:
            return {
                "title": input_text[:50],
                "description": input_text,
                "priority": "medium",
                "status": "todo",
                "tags": [],
                "summary": "Auto-generated task"
            }
    
    def generate_task_summary(self, task_title: str, task_description: str) -> str:
        """Generate AI-powered task summary"""
        prompt = f"""
        Create a concise, actionable summary for this task:
        Title: {task_title}
        Description: {task_description}
        
        Summary (1-2 sentences):
        """
        
        response = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=100,
            temperature=0.5
        )
        
        return response.choices[0].message.content.strip()
    
    def suggest_next_action(self, tasks: List[Dict[str, Any]]) -> str:
        """AI suggests what to work on next"""
        task_list = "\n".join([f"- {t['title']} ({t['status']}, {t['priority']})" for t in tasks])
        
        prompt = f"""
        Based on these tasks, suggest the NEXT most important task to work on:
        {task_list}
        
        Recommendation (task title + reason):
        """
        
        response = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=150,
            temperature=0.7
        )
        
        return response.choices[0].message.content.strip()