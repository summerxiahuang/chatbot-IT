from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import requests
import json

app = Flask(__name__)
CORS(app)

# Ollama API endpoint (default local installation)
OLLAMA_API_URL = "http://localhost:11434/api/generate"

# Load your Q&A documentation
QA_DOCUMENTATION = """
# IT Department Q&A Documentation

## Q1: How do I reset my chemistry lab computer password?
A: Contact the IT help desk at it-help@chem.edu or visit Room 101 in the Chemistry Building. Bring your student/faculty ID. Password resets typically take 5-10 minutes.

## Q2: What software is available in the chemistry computer labs?
A: All labs have ChemDraw, Gaussian, MATLAB, Python (Anaconda distribution), Origin, and Microsoft Office. Specialized software like NMR analysis tools are available in specific labs.

## Q3: How do I access the departmental file server?
A: On campus: Connect to \\\\chem-files.university.edu using your university credentials. Off campus: Use the VPN first, then connect to the file server.

## Q4: Who do I contact for instrument computer issues?
A: For NMR computers: Dr. Smith (ext. 1234). For Mass Spec: Dr. Johnson (ext. 5678). For general lab computers: IT help desk (ext. 9999).

---
Add more Q&As here as your documentation grows.
"""

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get('message', '')
    
    try:
        # Create the prompt with your Q&A documentation
        system_prompt = f"""You are a helpful IT support chatbot for the Chemistry Department. 
Answer questions based on the following Q&A documentation. If the question is not covered in the documentation, 
politely say so and suggest contacting the IT help desk.

{QA_DOCUMENTATION}

Be concise, friendly, and helpful. If you're referencing specific information from the Q&A docs, 
mention it clearly."""

        full_prompt = f"{system_prompt}\n\nUser Question: {user_message}\n\nAssistant:"

        # Call Ollama API
        response = requests.post(
            OLLAMA_API_URL,
            json={
                "model": "llama3.2",  # You can change this to other models
                "prompt": full_prompt,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "num_predict": 512
                }
            },
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            response_text = result.get('response', 'Sorry, I could not generate a response.')
            return jsonify({'response': response_text})
        else:
            return jsonify({
                'response': f'Error connecting to Ollama. Make sure Ollama is running. Status code: {response.status_code}'
            })
    
    except requests.exceptions.ConnectionError:
        return jsonify({
            'response': 'Error: Cannot connect to Ollama. Make sure Ollama is installed and running (try: ollama serve)'
        })
    except Exception as e:
        return jsonify({'response': f'Error: {str(e)}'})

@app.route('/health', methods=['GET'])
def health():
    """Check if Ollama is running and model is available"""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get('models', [])
            model_names = [m['name'] for m in models]
            return jsonify({
                'ollama_running': True,
                'models_available': model_names
            })
    except:
        return jsonify({
            'ollama_running': False,
            'models_available': []
        })

if __name__ == '__main__':
    print("\n" + "="*50)
    print("Chemistry IT Support Chatbot")
    print("="*50)
    print("\nMake sure Ollama is running!")
    print("If not installed, visit: https://ollama.ai")
    print("\nChecking Ollama status...")
    
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=2)
        if response.status_code == 200:
            models = response.json().get('models', [])
            if models:
                print("✓ Ollama is running")
                print(f"✓ Available models: {', '.join([m['name'] for m in models])}")
            else:
                print("⚠ Ollama is running but no models installed")
                print("  Run: ollama pull llama3.2")
        else:
            print("✗ Ollama is not responding correctly")
    except:
        print("✗ Ollama is not running")
        print("  Start it with: ollama serve")
        print("  Or install from: https://ollama.ai")
    
    print("\nStarting Flask server...")
    print("Open: http://localhost:5000")
    print("="*50 + "\n")
    
    app.run(debug=True, port=5000)