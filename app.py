from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import time

app = Flask(__name__)
CORS(app)

#  GROQ API -GRATUITE
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_API_KEY = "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" 

headers = {
    "Authorization": f"Bearer {GROQ_API_KEY}",
    "Content-Type": "application/json"
}

@app.route('/ask', methods=['POST'])
def ask_question():
    try:
        print('📨 Received request...')
        data = request.get_json()
        question = data['message']
        history = data.get('history', [])  # <-- NEW: Get conversation history
        print(f"Question: {question}")
        print(f"History: {history}")
        
        # Build the messages payload with conversation history
        messages = [
            {
                "role": "system", 
                "content": "You are a multilingual AI assistant for enterprise systems. Respond in the same language as the user's question. Support English, French, Arabic, and Spanish. Provide accurate technical responses about SupplierMDM, PDC, microfrontends, and .NET/Angular technologies."
            }
        ]
        
        # Add conversation history to the messages
        for exchange in history:
            messages.append({"role": "user", "content": exchange['user']})
            messages.append({"role": "assistant", "content": exchange['assistant']})
        
        # Add the current question
        messages.append({"role": "user", "content": question})
        
        # Payload pour Groq API avec LLaMA 3
        payload = {
            "model": "llama-3.3-70b-versatile",
            "messages": messages,  # <-- Use the built messages list with history
            "temperature": 0.7,
            "max_tokens": 500
        }
        
        response = requests.post(GROQ_API_URL, headers=headers, json=payload, timeout=30)
        
        print(f"📊 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            response_data = response.json()
            print(f"🤖 Response: {response_data}")
            
            # Extraction de la réponse
            if 'choices' in response_data and len(response_data['choices']) > 0:
                generated_text = response_data['choices'][0]['message']['content']
                print(f"Answer: {generated_text}")
                return jsonify({"response": generated_text}), 200
            else:
                return jsonify({"error": "No response generated"}), 500
                
        else:
            error_msg = response.json().get('error', {}).get('message', 'Unknown error')
            print(f"Groq Error: {error_msg}")
            return jsonify({"error": f"AI service error: {error_msg}"}), 500
            
    except Exception as e:
        print(f" Server Error: {str(e)}")
        return jsonify({"error": f"Internal error: {str(e)}"}), 500

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        "status": "OK", 
        "service": "Groq AI Chat",
        "model": "llama3-8b-8192"
    }), 200

if __name__ == '__main__':
    print("Starting Flask server with Groq AI...")
    print("Using Groq API with LLaMA 3 (Free)")
    app.run(port=5000, debug=True)