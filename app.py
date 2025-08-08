import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
app = Flask(__name__)

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    print("WARNING: OPENAI_API_KEY is not set. Set it in .env or environment variables.")

client = OpenAI(api_key=OPENAI_API_KEY)

POST_PROMPT = lambda business, topic, style, audience: f"""
You are an expert social media copywriter. Create 3 short, catchy social posts for {business}.
Topic: {topic}
Style: {style}
Audience: {audience}

Rules:
- Each post 1–2 sentences max.
- Include 1 relevant emoji, but never more than 2.
- Avoid hashtags unless they add value (max 2).
- Make posts distinct (different angles).
- Return JSON with schema:
{{
  "posts": [
    {{"text": "...", "image_idea": "..."}}
  ],
  "alt_text_suggestions": ["...", "..."]
}}
"""

@app.route("/")
def index():
    return render_template("index.html")

@app.post("/generate")
def generate():
    data = request.get_json(force=True)
    business = data.get("business", "").strip() or "Mali lokalni biznis"
    topic = data.get("topic", "").strip() or "Akcija -20% ovog vikenda"
    style = data.get("style", "prijateljski i duhovit")
    audience = data.get("audience", "lokalni kupci")

    prompt = POST_PROMPT(business, topic, style, audience)

    try:
        resp = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role":"user","content": prompt}],
            temperature=0.8,
            response_format={ "type": "json_object" }
        )
        content = resp.choices[0].message.content
        return jsonify({"ok": True, "result": content})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
