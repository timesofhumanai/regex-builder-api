from flask import Flask, request, jsonify
from openai import OpenAI
import os

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def home():
    # 1. BROWSER TEST
    if request.method == 'GET':
        key_status = "Found" if os.environ.get("OPENAI_API_KEY") else "MISSING"
        return jsonify({
            "status": "Online",
            "service": "Regex Builder API",
            "message": "The API is ready. Send a POST request to generate Regex.",
            "api_key_check": key_status
        })

    # 2. THE REAL TOOL (POST Request)
    try:
        # Check Key
        my_api_key = os.environ.get("OPENAI_API_KEY")
        if not my_api_key:
            return jsonify({"error": "Configuration Error: OPENAI_API_KEY is missing"}), 500

        # Connect
        client = OpenAI(api_key=my_api_key)

        # Get Text
        data = request.get_json()
        if not data or 'text' not in data:
            return jsonify({"error": "Please send JSON with a 'text' field"}), 400
        
        messy_text = data['text']

        # === THE REGEX BRAIN ===
        prompt = f"""
        Act as a Senior Software Engineer. 
        Create a Regular Expression (Regex) pattern for the following requirement.
        Return ONLY valid JSON in this format: 
        {{ "regex_pattern": "^[a-z]+$", "explanation": "Brief explanation of how it works" }}.
        
        Requirement: {messy_text}
        """

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a Regex generator. Output only raw JSON."},
                {"role": "user", "content": prompt}
            ]
        )
        # ========================
        
        return jsonify({"cleaned_data": response.choices[0].message.content})

    except Exception as e:
        return jsonify({"error": f"Processing Failed: {str(e)}"}), 500

if __name__ == '__main__':
    app.run()