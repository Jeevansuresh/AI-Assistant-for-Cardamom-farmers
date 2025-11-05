from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import threading
import time
from datetime import datetime
from werkzeug.utils import secure_filename
import uuid

# Import your custom modules (same as original)
try:
    from predict_model import get_prediction
    from llm_handler import get_llm_advice, get_scenario_list, get_scenario_analysis, get_general_response
    MODULES_AVAILABLE = True
except ImportError:
    MODULES_AVAILABLE = False
    print("Warning: Custom modules not found. Using mock functions for demo.")

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Create uploads directory
os.makedirs('uploads', exist_ok=True)

# User state management
user_states = {}

# Allowed file extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/send_message', methods=['POST'])
def send_message():
    try:
        data = request.json
        message = data.get('message', '').strip()
        user_id = data.get('user_id', 'default_user')

        if not message:
            return jsonify({'error': 'Empty message'}), 400

        # Process the message
        response = process_text_message(message, user_id)

        return jsonify({
            'response': response,
            'timestamp': datetime.now().strftime('%H:%M')
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/upload_image', methods=['POST'])
def upload_image():
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image provided'}), 400

        file = request.files['image']
        user_id = request.form.get('user_id', 'default_user')

        if file.filename == '':
            return jsonify({'error': 'No image selected'}), 400

        if file and allowed_file(file.filename):
            # Generate unique filename
            filename = str(uuid.uuid4()) + '_' + secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            # Process image
            response = process_image(filepath, user_id)

            # Clean up file after processing
            try:
                os.remove(filepath)
            except:
                pass

            return jsonify({
                'response': response,
                'timestamp': datetime.now().strftime('%H:%M')
            })

        return jsonify({'error': 'Invalid file type'}), 400

    except Exception as e:
        return jsonify({'error': str(e)}), 500

def process_image(image_path, user_id):
    try:
        # Reset user state
        user_states[user_id] = None

        if MODULES_AVAILABLE:
            # Get prediction and advice
            disease = get_prediction(image_path)
            advice = get_llm_advice(disease)
        else:
            # Mock response for demo
            advice = """🔬 Image Analysis Complete!

Detected: Healthy Cardamom Leaf

✅ Your cardamom plant appears healthy! Here are some preventive care tips:

• Maintain proper drainage
• Monitor for early disease signs
• Apply organic fertilizers regularly
• Ensure adequate spacing between plants"""

        return advice

    except Exception as e:
        return f"❌ Error processing image: {str(e)}"

def process_text_message(text, user_id):
    try:
        text_lower = text.lower()
        response = ""

        current_state = user_states.get(user_id)

        if current_state == 'awaiting_scenario_choice':
            try:
                scenario_id = int(text.strip())
                if MODULES_AVAILABLE:
                    response = get_scenario_analysis(scenario_id)
                else:
                    response = f"""📊 Scenario Analysis #{scenario_id}

Risk Assessment: Medium

🌧️ Weather Conditions:
• High humidity predicted
• Monsoon season approaching

⚠️ Recommended Actions:
• Improve drainage systems
• Apply preventive fungicides
• Monitor plants closely
• Harvest mature pods early"""
                user_states[user_id] = None
            except ValueError:
                response = "❌ Invalid input. Please reply with a number from the scenario list."
                # Keep user state for retry

        elif 'scenario' in text_lower or 'risk' in text_lower:
            if MODULES_AVAILABLE:
                response = get_scenario_list()
            else:
                response = """📋 Available Risk Scenarios:

1. High Humidity + Heavy Rainfall
2. Temperature Fluctuations
3. Pest Outbreak Risk
4. Soil pH Imbalance
5. Nutrient Deficiency

💬 Reply with a number (1-5) to analyze that scenario."""
            user_states[user_id] = 'awaiting_scenario_choice'

        elif 'help' in text_lower or 'menu' in text_lower:
            response = """🌱 Welcome to the Cardamom AI Assistant!

Here's what I can help you with:

📷 **Disease Detection**
• Upload a photo of your cardamom leaf
• Get instant disease diagnosis
• Receive treatment recommendations

📊 **Risk Analysis**
• Type 'scenario' or 'risk' for farm risk analysis
• Get personalized prevention strategies

💬 **General Questions**
• Ask about cardamom diseases
• Get farming tips and advice
• Learn about prevention methods

Just type your question or upload an image to get started! 🚀"""

        else:
            if MODULES_AVAILABLE:
                response = get_general_response(text)
            else:
                response = f"""🧠 I understand you're asking about: '{text}'

As an AI assistant specialized in cardamom farming, I can help you with:

• Disease identification and treatment
• Preventive farming practices
• Risk scenario analysis
• General cardamom cultivation advice

Could you provide more specific details about your cardamom farming concern?"""

        return response

    except Exception as e:
        return f"❌ Error: {str(e)}"

# Mock functions if modules are not available
if not MODULES_AVAILABLE:
    def get_prediction(image_path):
        return "Healthy"

    def get_llm_advice(disease):
        return f"Analysis complete for {disease} condition."

    def get_scenario_list():
        return "Scenario list would be displayed here."

    def get_scenario_analysis(scenario_id):
        return f"Analysis for scenario {scenario_id}."

    def get_general_response(query):
        return f"Response to: {query}"

if __name__ == '__main__':
    print("Starting Flask server for WhatsApp Web Clone...")
    app.run(host='0.0.0.0', port=5001, debug=True)
