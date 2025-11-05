from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import threading
import time
from datetime import datetime
from werkzeug.utils import secure_filename
import uuid

# Import your custom modules (with improved contextual memory)
try:
    from llm_handler_improved import (
        get_llm_advice, get_scenario_list, get_scenario_analysis, 
        get_general_response, get_followup_advice, get_user_context,
        update_context, clear_user_context
    )
    MODULES_AVAILABLE = True
except ImportError:
    try:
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

# User state management (now integrated with contextual memory)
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

        # Process the message with contextual awareness
        response = process_text_message_contextual(message, user_id)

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

            # Process image with contextual awareness
            response = process_image_contextual(filepath, user_id)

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

@app.route('/api/clear_context', methods=['POST'])
def clear_context():
    """API endpoint to clear user context (for testing/reset)."""
    try:
        user_id = request.json.get('user_id', 'default_user')
        if MODULES_AVAILABLE and hasattr(clear_user_context, '__call__'):
            clear_user_context(user_id)
        user_states.pop(user_id, None)
        return jsonify({'message': 'Context cleared successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def process_image_contextual(image_path, user_id):
    """Process image with contextual awareness."""
    try:
        # Reset any scenario state when processing image
        user_states[user_id] = None

        if MODULES_AVAILABLE:
            # Import here to handle both versions
            if hasattr(get_llm_advice, '__code__') and get_llm_advice.__code__.co_argcount > 1:
                # New version with user_id support
                from predict_model import get_prediction
                disease = get_prediction(image_path)
                advice = get_llm_advice(disease, user_id)
            else:
                # Original version without user_id
                from predict_model import get_prediction
                disease = get_prediction(image_path)
                advice = get_llm_advice(disease)
        else:
            # Mock response for demo
            advice = """🔬 Oh! I can see some concerning signs on this leaf.

It looks like **Blight1000** has been detected on your cardamom plant. Don't worry - we can definitely manage this together!

Here's what you need to do right away:

**Immediate Actions:**
• Apply Mancozeb fungicide **every 10 days** for the next month
• Remove and destroy all affected leaves immediately  
• Improve drainage around your plants within the next 2 days

**Weekly Schedule:**
• **Week 1-2**: Spray Mancozeb every 10 days (that's 3 treatments)
• **Week 3-4**: Continue every 10 days if symptoms persist
• **Daily**: Check other plants for early signs

I'll help you track this treatment - just ask me anytime about your progress! 🌱"""

        return advice

    except Exception as e:
        return f"❌ I encountered an issue analyzing your image: {str(e)}"

def process_text_message_contextual(text, user_id):
    """Process text message with full contextual awareness."""
    try:
        text_lower = text.lower()
        response = ""

        current_state = user_states.get(user_id)

        # Handle scenario selection workflow
        if current_state == 'awaiting_scenario_choice':
            try:
                scenario_id = int(text.strip())
                if MODULES_AVAILABLE:
                    if hasattr(get_scenario_analysis, '__code__') and get_scenario_analysis.__code__.co_argcount > 1:
                        response = get_scenario_analysis(scenario_id, user_id)
                    else:
                        response = get_scenario_analysis(scenario_id)
                else:
                    response = f"""Looking at scenario #{scenario_id} for your farm...

**Risk Assessment:** Medium to High Risk

**Main Concerns I See:**
This scenario shows high humidity with heavy rainfall predicted - perfect conditions for fungal diseases like the blight we need to watch for.

**Your Action Plan:**
• **This Week**: Apply preventive fungicide (Mancozeb) **every 7 days**
• **Next 2 Weeks**: Monitor plants **daily** for early symptoms  
• **Drainage Check**: Improve field drainage **within 3 days**
• **Plant Spacing**: Increase airflow by pruning **this weekend**

I'm keeping track of this scenario for you. Ask me anytime about adjusting this plan based on what you observe! 📊"""
                user_states[user_id] = None
            except ValueError:
                response = "I didn't get that number clearly. Could you please reply with just the scenario number (like 1, 2, 3, etc.) from the list?"

        # Handle scenario/risk requests
        elif 'scenario' in text_lower or 'risk' in text_lower:
            if MODULES_AVAILABLE:
                if hasattr(get_scenario_list, '__code__') and get_scenario_list.__code__.co_argcount > 0:
                    response = get_scenario_list(user_id)
                else:
                    response = get_scenario_list()
            else:
                response = """🌿 Let me show you the risk scenarios I can analyze for your cardamom farm:

**Available Risk Scenarios:**

1. **High Humidity + Heavy Rainfall** (Kottayam, June)
2. **Temperature Fluctuations** (Wayanad, March) 
3. **Monsoon Disease Risk** (Idukki, July)
4. **Pest Outbreak Conditions** (Palakkad, August)
5. **Soil Drainage Issues** (Kasaragod, September)

Just tell me which number interests you and I'll give you a detailed analysis with specific actions for your farm! 📊"""
            user_states[user_id] = 'awaiting_scenario_choice'

        # Handle help/menu requests
        elif 'help' in text_lower or 'menu' in text_lower:
            response = """🌱 Hello! I'm your personal cardamom farming assistant!

**Here's how I can help you:**

🔬 **Disease Detection**
• Send me a photo of any leaf - I'll identify diseases instantly
• Get specific treatment plans with exact schedules
• Track your treatment progress

📊 **Risk Analysis** 
• Type 'scenario' to analyze weather and disease risks
• Get customized prevention strategies for your area

💬 **Ongoing Support**
• Ask me anything about cardamom farming
• I remember our conversations and your specific situation
• Get follow-up advice on treatments

I'm here to be your farming partner - just upload a photo or ask me anything! What can I help you with today? 🚀"""

        # Handle general questions with context
        else:
            if MODULES_AVAILABLE:
                # Check if we have contextual functions available
                if hasattr(get_followup_advice, '__call__') and get_user_context(user_id).get('last_detected_disease'):
                    # This looks like a follow-up question about a detected disease
                    response = get_followup_advice(text, user_id)
                elif hasattr(get_general_response, '__code__') and get_general_response.__code__.co_argcount > 1:
                    response = get_general_response(text, user_id)
                else:
                    response = get_general_response(text)
            else:
                # Mock contextual response
                response = f"""I understand you're asking about: "{text}"

As your cardamom farming assistant, I'm here to help! Here's what I can tell you:

**For your specific question:**
Let me provide you with practical advice tailored to cardamom farming in Kerala.

**What I remember:**
I'm keeping track of our conversation to give you better, more personalized help each time.

**Need more specific help?**
• Upload a leaf photo for disease detection
• Ask about "scenarios" for risk analysis  
• Tell me more details about your specific farming situation

What specific aspect would you like me to focus on for your cardamom farm? 🌱"""

        return response

    except Exception as e:
        return f"❌ I encountered an issue: {str(e)}"

# Mock functions if modules are not available
if not MODULES_AVAILABLE:
    def get_prediction(image_path):
        return "Blight1000"

    def get_llm_advice(disease, user_id=None):
        return f"Mock analysis for {disease}."

    def get_scenario_list(user_id=None):
        return "Mock scenario list."

    def get_scenario_analysis(scenario_id, user_id=None):
        return f"Mock analysis for scenario {scenario_id}."

    def get_general_response(query, user_id=None):
        return f"Mock response to: {query}"

    def get_followup_advice(query, user_id=None):
        return f"Mock follow-up response to: {query}"

if __name__ == '__main__':
    print("Starting Flask server for WhatsApp Web Clone with Contextual Memory...")
    print("🧠 Enhanced with contextual assistant capabilities!")
    app.run(host='0.0.0.0', port=5001, debug=True)
