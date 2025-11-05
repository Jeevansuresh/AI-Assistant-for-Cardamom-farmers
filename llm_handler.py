import subprocess
import pandas as pd
from datetime import datetime

# Simple memory for conversations
user_memory = {}

def get_llm_advice(disease_name: str) -> str:
    """Disease detection - SHORT responses only!"""
    if not disease_name or "error" in disease_name.lower():
        return "Can't see the disease clearly. Try another photo?"

    if "healthy" in disease_name.lower():
        return """✅ Plant looks healthy!

Keep it up:
• Water but drain well  
• Check weekly for issues
• Compost monthly"""

    # Store what we detected
    user_memory['last_disease'] = disease_name
    user_memory['detected_at'] = datetime.now()

    # SUPER short prompt for brief responses
    prompt = f"""You found {disease_name} on cardamom. Give SHORT advice (max 60 words):

1. Quick "Oh, that's [disease]!" 
2. What to do NOW
3. Treatment schedule (specific days/weeks)

Be conversational but brief - like texting a farmer friend."""

    return _call_ollama(prompt)

def get_scenario_list() -> str:
    """Short scenario list."""
    try:
        df = pd.read_csv("cardamom_disease_scenarios.csv")
        scenarios = df[["scenario_id", "risk_category", "month", "location"]]
        return "🌿 Pick a scenario (reply with number):\n\n" + scenarios.to_string(index=False)
    except:
        return "Can't load scenarios right now."

def get_scenario_analysis(scenario_id: int) -> str:
    """Short scenario analysis."""
    try:
        df = pd.read_csv("cardamom_disease_scenarios.csv")
        if scenario_id not in df["scenario_id"].values:
            return f"Invalid number. Try 1-{len(df)}."

        row = df[df["scenario_id"] == scenario_id].iloc[0]

        prompt = f"""Scenario #{scenario_id}: {row.get('risk_category')} risk in {row.get('month')}.

Give brief advice (max 50 words):
- Main risk
- What to do (with timing)
- What to watch for"""

        return _call_ollama(prompt)
    except:
        return "Error loading scenario."

def get_general_response(user_query: str) -> str:
    """Handle questions - keep it SHORT!"""
    context = ""

    # Add context if we recently detected something
    if 'last_disease' in user_memory:
        time_diff = datetime.now() - user_memory['detected_at']
        if time_diff.days == 0:
            context = f"Earlier I found {user_memory['last_disease']} on their plants."

    prompt = f"""Cardamom farming question: "{user_query}"
{f'Context: {context}' if context else ''}

Answer briefly (max 50 words). Sound like a helpful farming buddy."""

    return _call_ollama(prompt)

def _call_ollama(prompt: str) -> str:
    """Call LLM with strict length limits."""
    try:
        result = subprocess.run(
            ["ollama", "run", "mistral:7b"],
            input=prompt.encode("utf-8"),
            capture_output=True,
            timeout=90
        )

        if result.returncode != 0:
            return "LLM offline. Try again?"

        response = result.stdout.decode("utf-8").strip()

        # HARD LIMIT: Cut off after 200 characters
        if len(response) > 200:
            response = response[:200] + "..."

        # HARD LIMIT: Max 3 lines
        lines = response.split('\n')
        if len(lines) > 3:
            response = '\n'.join(lines[:3])

        return response

    except:
        return "Error - try asking again?"
