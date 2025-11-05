import subprocess
import pandas as pd

def get_llm_advice(disease_name: str) -> str:
    """Calls a local LLM for advice based on a detected disease name."""
    if not disease_name or "error" in disease_name.lower():
        return "Could not identify a disease from the image. Please try another picture."

    if "healthy" in disease_name.lower():
        prompt = "The cardamom plant is healthy. Provide a brief list of general best practices to maintain its health, focusing on soil, water, and pest prevention. Be concise and encouraging."
    else:
        prompt = (
            "You are an AI assistant for cardamom farmers in Kerala, India. "
            "Your tone is helpful and direct. Provide a response for the detected disease with the following strict structure:\n\n"
            "**Detected Disease:** [DISEASE_NAME]\n\n"
            "**1. Brief Description:** [A simple, one-sentence explanation.]\n\n"
            "**2. Prevention Steps:** [A numbered list of 3-4 key preventative measures.]\n\n"
            "**3. Management/Control:** [A numbered list of 3-4 immediate actions.]\n\n"
            f"SCENARIO DATA:\nThe detected disease is {disease_name}."
        )
    return _call_ollama(prompt)

def get_scenario_list() -> str:
    """Reads the scenarios from CSV and formats them for display."""
    try:
        df = pd.read_csv("cardamom_disease_scenarios.csv")
        scenario_table = df[["scenario_id", "risk_category", "month", "location"]]
        intro = "🌿 Please select a scenario by replying with its number (1-9):\n\n"
        table_string = scenario_table.to_string(index=False)
        return intro + table_string
    except Exception as e:
        return f"Error reading scenarios: {e}"

def get_scenario_analysis(scenario_id: int) -> str:
    """Gets LLM analysis for a specific scenario ID, with a concise prompt for Mistral 7B."""
    try:
        df = pd.read_csv("cardamom_disease_scenarios.csv")
        if scenario_id not in df["scenario_id"].values:
            return f"Invalid selection. Please choose a number between 1 and {len(df)}."
        row = df[df["scenario_id"] == scenario_id].iloc[0]
        # Only include the most relevant fields for brevity
        fields_to_include = [
            "risk_category", "month", "location", "plantation_age", "previous_infection", "soil_drainage", "plant_spacing"
        ]
        scenario_text = "\n".join([
            f"{col.replace('_', ' ').title()}: {row[col]}" for col in fields_to_include if col in row
        ])
        # Concise prompt for Mistral 7B
        base_prompt = (
            "You are an agricultural assistant for cardamom farmers in Kerala. "
            "Given the following scenario, briefly assess the main disease risks and suggest 2-3 key actions. "
            "Be concise and practical.\n\nSCENARIO DATA:\n"
        )
        full_prompt = f"{base_prompt}{scenario_text}"
        return _call_ollama(full_prompt)
    except Exception as e:
        return f"An error occurred during analysis: {e}"

def get_general_response(user_query: str) -> str:
    """Handles general user questions by passing them to the LLM."""
    prompt = (
        "You are a helpful AI assistant with knowledge about agriculture, especially cardamom farming in Kerala. "
        "Answer the user's question clearly and concisely. If the question is outside your expertise, say so politely.\n\n"
        f"User question: \"{user_query}\""
    )
    return _call_ollama(prompt)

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
            return "Error: The AI model backend is not responding correctly."
        return result.stdout.decode("utf-8").strip()
    except Exception as e:
        return f"An unexpected error occurred with the LLM: {e}"