import subprocess
import pandas as pd
from datetime import datetime
from typing import Dict, List, Optional

# Global conversation context storage
conversation_contexts: Dict[str, Dict] = {}

def get_user_context(user_id: str = "default") -> Dict:
    """Get or create conversation context for a user."""
    if user_id not in conversation_contexts:
        conversation_contexts[user_id] = {
            "last_detected_disease": None,
            "conversation_history": [],
            "current_scenario": None,
            "farm_info": {},
            "last_advice_given": None,
            "detection_timestamp": None
        }
    return conversation_contexts[user_id]

def update_context(user_id: str, **kwargs) -> None:
    """Update user context with new information."""
    context = get_user_context(user_id)
    context.update(kwargs)
    context["last_interaction"] = datetime.now()

def add_to_history(user_id: str, user_input: str, bot_response: str) -> None:
    """Add interaction to conversation history."""
    context = get_user_context(user_id)
    context["conversation_history"].append({
        "timestamp": datetime.now(),
        "user": user_input,
        "bot": bot_response
    })
    # Keep only last 10 interactions to avoid memory bloat
    if len(context["conversation_history"]) > 10:
        context["conversation_history"] = context["conversation_history"][-10:]

def get_llm_advice(disease_name: str, user_id: str = "default") -> str:
    """Calls a local LLM for advice based on a detected disease name with conversational context."""
    context = get_user_context(user_id)

    if not disease_name or "error" in disease_name.lower():
        response = "I couldn't identify any disease from that image. Could you try uploading another photo? Make sure the leaf is clearly visible and well-lit."
        add_to_history(user_id, "uploaded_image", response)
        return response

    if "healthy" in disease_name.lower():
        update_context(user_id, last_detected_disease="healthy", detection_timestamp=datetime.now())
        response = """Great news! 🌿 Your cardamom plant looks healthy!

To keep it that way, here's what I recommend:
• Water regularly but ensure good drainage
• Apply organic compost every 2-3 months  
• Monitor for early disease signs weekly
• Maintain proper plant spacing for air circulation
• Keep the area weed-free

Your plants are in good shape - keep up the excellent care! 👍"""
        add_to_history(user_id, "uploaded_image", response)
        return response

    # Update context with detected disease
    update_context(user_id, 
                  last_detected_disease=disease_name, 
                  detection_timestamp=datetime.now(),
                  last_advice_given="initial_detection")

    # More conversational and assistant-like prompt
    prompt = f"""You are a friendly cardamom farming assistant in Kerala. A farmer just uploaded an image and you detected {disease_name}.

Respond in a conversational, helpful tone like a knowledgeable friend. Start by acknowledging the detection, then provide immediate actionable advice.

Structure your response naturally but include:
1. A friendly acknowledgment of the disease detection
2. What this means for their farm
3. Immediate actions they should take (with specific frequencies/intervals)
4. Reassurance and encouragement

Be specific about treatment schedules (e.g., "every 10 days", "twice weekly") and sound like you're personally guiding them.

The detected disease is: {disease_name}"""

    response = _call_ollama(prompt)
    add_to_history(user_id, "uploaded_image", response)
    return response

def get_scenario_list(user_id: str = "default") -> str:
    """Reads the scenarios from CSV and formats them for display."""
    try:
        df = pd.read_csv("cardamom_disease_scenarios.csv")
        scenario_table = df[["scenario_id", "risk_category", "month", "location"]]

        context = get_user_context(user_id)
        update_context(user_id, current_scenario="selecting")

        intro = """🌿 I can help you analyze different risk scenarios for your cardamom farm. 

Here are the available scenarios - just reply with the number you'd like me to analyze:

"""
        table_string = scenario_table.to_string(index=False)
        response = intro + table_string
        add_to_history(user_id, "scenario_request", response)
        return response
    except Exception as e:
        return f"I'm having trouble loading the scenario data right now: {e}"

def get_scenario_analysis(scenario_id: int, user_id: str = "default") -> str:
    """Gets LLM analysis for a specific scenario ID with conversational context."""
    try:
        df = pd.read_csv("cardamom_disease_scenarios.csv")
        if scenario_id not in df["scenario_id"].values:
            return f"That scenario number isn't available. Please choose between 1 and {len(df)}."

        row = df[df["scenario_id"] == scenario_id].iloc[0]
        update_context(user_id, current_scenario=scenario_id)

        fields_to_include = [
            "risk_category", "month", "location", "plantation_age", "previous_infection", 
            "soil_drainage", "plant_spacing", "weather_pattern", "humidity_level"
        ]

        scenario_details = "\n".join([
            f"{col.replace('_', ' ').title()}: {row[col]}" 
            for col in fields_to_include if col in row
        ])

        prompt = f"""You are a personal cardamom farming consultant in Kerala. A farmer has asked you to analyze scenario #{scenario_id}.

Review the scenario details and respond as their trusted advisor. Be conversational and specific:

1. Start with "Looking at scenario #{scenario_id}..."
2. Explain the main risks in simple terms
3. Give specific, actionable recommendations with timelines
4. End with encouragement and offer to help further

SCENARIO DETAILS:
{scenario_details}

Be practical, friendly, and specific about what they should do and when."""

        response = _call_ollama(prompt)
        add_to_history(user_id, f"scenario_{scenario_id}", response)
        return response

    except Exception as e:
        return f"I encountered an issue analyzing that scenario: {e}"

def get_general_response(user_query: str, user_id: str = "default") -> str:
    """Handles general user questions with full conversation context."""
    context = get_user_context(user_id)

    # Build context string from recent interactions
    context_info = ""

    # Add disease context if available
    if context.get("last_detected_disease"):
        time_since = datetime.now() - context.get("detection_timestamp", datetime.now())
        if time_since.days < 7:  # Recent detection
            context_info += f"Recently detected disease: {context['last_detected_disease']}\n"

    # Add scenario context if available  
    if context.get("current_scenario"):
        context_info += f"Currently discussing scenario: {context['current_scenario']}\n"

    # Add recent conversation snippets
    recent_history = context.get("conversation_history", [])[-3:]  # Last 3 interactions
    if recent_history:
        context_info += "Recent conversation context:\n"
        for item in recent_history:
            context_info += f"User: {item['user'][:50]}...\n"
            context_info += f"Assistant: {item['bot'][:50]}...\n"

    # Enhanced prompt with context
    prompt = f"""You are a helpful cardamom farming assistant in Kerala. You're having an ongoing conversation with a farmer.

CONVERSATION CONTEXT:
{context_info}

Current question: "{user_query}"

Respond naturally as their personal farming consultant. Reference previous context when relevant. If they're asking follow-up questions about a detected disease or scenario, acknowledge that connection and provide specific guidance.

Be conversational, helpful, and remember what you've already discussed with them."""

    response = _call_ollama(prompt)
    add_to_history(user_id, user_query, response)
    return response

def get_followup_advice(user_query: str, user_id: str = "default") -> str:
    """Handle follow-up questions about detected diseases with full context."""
    context = get_user_context(user_id)
    last_disease = context.get("last_detected_disease")

    if not last_disease:
        return get_general_response(user_query, user_id)

    detection_time = context.get("detection_timestamp")
    time_context = ""
    if detection_time:
        time_since = datetime.now() - detection_time
        if time_since.days == 0:
            time_context = "earlier today"
        elif time_since.days == 1:
            time_context = "yesterday"
        else:
            time_context = f"{time_since.days} days ago"

    prompt = f"""You are a cardamom farming consultant. You detected {last_disease} {time_context} for this farmer.

They're now asking: "{user_query}"

This is clearly a follow-up question about the {last_disease} you detected. Respond as their personal consultant who remembers the previous diagnosis:

1. Acknowledge that you remember detecting {last_disease}
2. Answer their specific question with detailed, actionable advice
3. Include specific schedules/intervals for treatments
4. Be encouraging and supportive

Focus on practical next steps they can take right now."""

    response = _call_ollama(prompt)
    add_to_history(user_id, user_query, response)
    return response

def _call_ollama(prompt: str) -> str:
    """A private helper function to run the Ollama subprocess."""
    try:
        result = subprocess.run(
            ["ollama", "run", "mistral:7b"],
            input=prompt.encode("utf-8"),
            capture_output=True,
            timeout=180
        )
        if result.returncode != 0:
            return "I'm having trouble connecting to my knowledge base right now. Please try again in a moment."
        return result.stdout.decode("utf-8").strip()
    except subprocess.TimeoutExpired:
        return "I'm taking a bit longer to think about this. Could you try asking again?"
    except Exception as e:
        return f"I encountered an unexpected issue: {e}"

# Utility functions for managing context
def clear_user_context(user_id: str = "default") -> None:
    """Clear conversation context for a user (useful for testing/reset)."""
    if user_id in conversation_contexts:
        del conversation_contexts[user_id]

def get_conversation_summary(user_id: str = "default") -> str:
    """Get a summary of the conversation for debugging."""
    context = get_user_context(user_id)
    summary = f"""User Context Summary:
- Last detected disease: {context.get('last_detected_disease', 'None')}
- Current scenario: {context.get('current_scenario', 'None')}  
- Conversation history length: {len(context.get('conversation_history', []))}
- Last interaction: {context.get('last_interaction', 'Never')}
"""
    return summary