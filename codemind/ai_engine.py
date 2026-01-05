"""
AI Engine for CodeMind
Handles all AI-powered features using Gemini API
"""
import google.generativeai as genai
from typing import List, Dict, Optional
import json
import re
from config import config
from database import db

class AIEngine:
    """AI-powered code assistance and analysis"""
    
    def __init__(self):
        api_key = config.get_api_key()
        if api_key:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel("gemini-1.5-flash")
            self.enabled = True
        else:
            self.model = None
            self.enabled = False
            print("⚠️  AI features disabled: No API key configured")
    
    def _generate(self, prompt: str) -> str:
        """Generate AI response"""
        if not self.enabled:
            return "❌ AI features are disabled. Please configure your API key."
        
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip() if response and hasattr(response, "text") else ""
        except Exception as e:
            return f"❌ AI Error: {str(e)}"
    
    def semantic_search(self, query: str, context_files: List[Dict]) -> Dict:
        """
        Semantic search across codebase
        Understands intent and finds relevant code
        """
        if not context_files:
            return {"answer": "No files indexed yet.", "relevant_files": []}
        
        # Build context for AI
        file_summaries = []
        for i, file_info in enumerate(context_files[:20]):  # Limit to prevent token overflow
            summary = f"File {i+1}: {file_info['filepath']}\n"
            summary += f"Language: {file_info['language']}\n"
            summary += f"Content Preview: {file_info.get('content', '')[:500]}...\n\n"
            file_summaries.append(summary)
        
        context = "\n".join(file_summaries)
        
        prompt = f"""You are analyzing a codebase. The user is asking: "{query}"

Here are the relevant files in the codebase:

{context}

Based on the code above, provide:
1. A direct answer to the user's question
2. Which specific files contain the relevant code
3. A brief explanation of how the code works

Format your response as:
ANSWER: [your answer]
FILES: [comma-separated list of file numbers that are most relevant]
EXPLANATION: [brief technical explanation]
"""
        
        response = self._generate(prompt)
        
        # Parse response
        answer_match = re.search(r'ANSWER:\s*(.+?)(?=FILES:|EXPLANATION:|$)', response, re.DOTALL)
        files_match = re.search(r'FILES:\s*(.+?)(?=EXPLANATION:|$)', response, re.DOTALL)
        explanation_match = re.search(r'EXPLANATION:\s*(.+?)$', response, re.DOTALL)
        
        answer = answer_match.group(1).strip() if answer_match else response
        files_str = files_match.group(1).strip() if files_match else ""
        explanation = explanation_match.group(1).strip() if explanation_match else ""
        
        # Extract file indices
        relevant_files = []
        if files_str:
            file_indices = re.findall(r'\d+', files_str)
            for idx_str in file_indices:
                idx = int(idx_str) - 1
                if 0 <= idx < len(context_files):
                    relevant_files.append(context_files[idx]['filepath'])
        
        return {
            "answer": answer,
            "relevant_files": relevant_files,
            "explanation": explanation
        }
    
    def analyze_code_patterns(self, code: str, language: str, filepath: str) -> List[Dict]:
        """
        Analyze code for patterns, anti-patterns, and suggestions
        """
        prompt = f"""Analyze this {language} code and identify:
1. Design patterns used (e.g., Singleton, Factory, Observer)
2. Common coding patterns (e.g., error handling, data validation)
3. Any anti-patterns or code smells
4. Suggestions for improvement

Code from: {filepath}

```{language.lower()}
{code[:3000]}  # Limit to prevent token overflow
```

Respond in JSON format:
{{
    "patterns": [
        {{"type": "design_pattern", "name": "PatternName", "description": "brief desc"}}
    ],
    "suggestions": ["suggestion1", "suggestion2"],
    "issues": ["issue1", "issue2"]
}}
"""
        
        response = self._generate(prompt)
        
        # Try to parse JSON response
        try:
            # Extract JSON if wrapped in markdown
            json_match = re.search(r'```json\s*(\{.+?\})\s*```', response, re.DOTALL)
            if json_match:
                response = json_match.group(1)
            
            result = json.loads(response)
            return result
        except json.JSONDecodeError:
            # Fallback if AI doesn't return proper JSON
            return {
                "patterns": [],
                "suggestions": ["Unable to parse AI response"],
                "issues": []
            }
    
    def find_similar_solutions(self, current_code: str, language: str, 
                              all_files: List[Dict]) -> List[Dict]:
        """
        Find similar code patterns in other projects
        Learns from past solutions
        """
        if not all_files:
            return []
        
        # Get code from different projects
        projects = {}
        for file_info in all_files:
            proj = file_info.get('project_path', 'Unknown')
            if proj not in projects:
                projects[proj] = []
            projects[proj].append(file_info)
        
        # Build prompt
        prompt = f"""I'm working on this {language} code:

```{language.lower()}
{current_code[:1000]}
```

I have previous projects with similar code. Find similar patterns or solutions I've used before that could help with the current code.

Previous code examples:
"""
        
        # Add samples from other projects
        for proj_name, files in list(projects.items())[:3]:
            prompt += f"\n--- From project: {proj_name} ---\n"
            for file_info in files[:2]:
                content = file_info.get('content', '')[:500]
                prompt += f"\nFile: {file_info['filename']}\n{content}\n"
        
        prompt += """

Based on the above, provide:
1. Similar patterns I've used before
2. How I could apply those patterns to my current code
3. Relevant files to reference

Respond in JSON format:
{
    "similar_patterns": ["pattern1", "pattern2"],
    "suggestions": ["suggestion1", "suggestion2"],
    "reference_files": ["file1", "file2"]
}
"""
        
        response = self._generate(prompt)
        
        try:
            json_match = re.search(r'```json\s*(\{.+?\})\s*```', response, re.DOTALL)
            if json_match:
                response = json_match.group(1)
            
            result = json.loads(response)
            return [result]
        except json.JSONDecodeError:
            return []
    
    def review_code(self, code: str, language: str) -> Dict:
        """
        Code review with AI
        Checks for bugs, security issues, performance problems
        """
        prompt = f"""Perform a thorough code review of this {language} code:

```{language.lower()}
{code[:4000]}
```

Analyze for:
1. Potential bugs or logic errors
2. Security vulnerabilities
3. Performance issues
4. Code style and best practices
5. Missing error handling

Respond in JSON format:
{{
    "bugs": [
        {{"severity": "high/medium/low", "issue": "description", "line": "approximate line", "fix": "suggestion"}}
    ],
    "security": [...],
    "performance": [...],
    "style": [...],
    "overall_score": 85,
    "summary": "brief summary"
}}
"""
        
        response = self._generate(prompt)
        
        try:
            json_match = re.search(r'```json\s*(\{.+?\})\s*```', response, re.DOTALL)
            if json_match:
                response = json_match.group(1)
            
            result = json.loads(response)
            return result
        except json.JSONDecodeError:
            return {
                "bugs": [],
                "security": [],
                "performance": [],
                "style": [],
                "overall_score": 0,
                "summary": "Unable to parse review results"
            }
    
    def generate_commit_message(self, diff_content: str, files_changed: List[str]) -> str:
        """
        Generate meaningful commit message from git diff
        """
        files_str = ", ".join(files_changed[:5])
        if len(files_changed) > 5:
            files_str += f" and {len(files_changed) - 5} more"
        
        prompt = f"""Generate a concise, meaningful git commit message for these changes.

Files changed: {files_str}

Changes:
```diff
{diff_content[:2000]}
```

Follow conventional commit format:
- feat: new feature
- fix: bug fix
- refactor: code refactoring
- docs: documentation
- style: formatting
- test: tests
- chore: maintenance

Provide ONLY the commit message, nothing else. Keep it under 72 characters for the first line.
"""
        
        message = self._generate(prompt)
        
        # Clean up the response
        message = message.strip().strip('"').strip("'")
        lines = message.split('\n')
        
        # Return first line (summary) and optional body
        return lines[0] if lines else "chore: update files"
    
    def generate_documentation(self, code: str, language: str) -> str:
        """
        Generate documentation for code
        """
        prompt = f"""Generate comprehensive documentation for this {language} code:

```{language.lower()}
{code[:3000]}
```

Include:
1. Overview of what the code does
2. Function/class descriptions
3. Parameters and return values
4. Usage examples
5. Any important notes or warnings

Format as markdown.
"""
        
        return self._generate(prompt)
    
    def explain_error(self, error_message: str, code_context: str, language: str) -> str:
        """
        Explain an error and suggest fixes
        """
        prompt = f"""A {language} program produced this error:

```
{error_message}
```

Code context:
```{language.lower()}
{code_context[:1500]}
```

Explain:
1. What caused the error
2. How to fix it
3. How to prevent similar errors in the future

Be specific and actionable.
"""
        
        return self._generate(prompt)
    
    def convert_code(self, code: str, from_lang: str, to_lang: str) -> str:
        """
        Convert code from one language to another
        """
        prompt = f"""Convert this {from_lang} code to {to_lang}:

```{from_lang.lower()}
{code}
```

Provide ONLY the converted code, no explanations. Maintain the same logic and structure.
Include comments to explain any language-specific conversions.
"""
        
        response = self._generate(prompt)
        
        # Extract code block if wrapped
        code_match = re.search(r'```\w*\s*(.+?)\s*```', response, re.DOTALL)
        if code_match:
            return code_match.group(1).strip()
        
        return response
    
    def chat(self, query: str, context: str = "") -> str:
        """
        General chat with code context
        """
        prompt = query
        if context:
            prompt = f"""Context from codebase:
{context[:2000]}

User question: {query}

Answer the user's question based on the context provided.
"""
        
        return self._generate(prompt)

# Global AI engine instance
ai = AIEngine()
