from flask import Flask, render_template, request, jsonify
import os
from google.cloud import dialogflow
from google.cloud.dialogflow_v2.types import TextInput, QueryInput
import re
import google.generativeai as genai

os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "credenciales.json"

DIALOGFLOW_PROJECT_ID = "wordquestbot"
DIALOGFLOW_LANGUAGE_CODE = 'es'
SESSION_ID = 'current-user-id'

app = Flask(__name__)

genai.configure(api_key="AIzaSyDyICr_6oQ9mTicqaE0PeLs_bISrm38quY")
gemini_model = genai.GenerativeModel("models/gemini-1.5-pro-latest")

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/send_message", methods=['POST'])
def send_message():
    try:
        import unicodedata

        user_message = request.form['message'].lower().strip()

        # ❌ Filtro de malas palabras
        palabras_prohibidas = ["tonto", "idiota", "estúpido", "estupido", "estúpida", "estupida", "pendeja", "cerota", "bitch", "slut", "prostituta", "prostituto", "mierda", "imbécil", "damm", "dammit","dammt", "imbecil", "maldito", "bobo", "puto", "freaking", "pussy", "follar", "fuck", "shit", "mierda", "cagar", "cague", "cagué", "nigga", "nigger", "maricón", "marico", "marica", "maricon", "verga", "dick", "pija", "coño", "cabron", "cabrón", "cabrona", "pndja", "pndjo", "pendeja", "pendejo", "cerote", "culero", "culo", "sissy", "ass", "asshole", "fucking", "shitty", "puta"]
        for palabra in palabras_prohibidas:
            if palabra in user_message:
                return jsonify({'reply': 'Por favor, no uses palabras inapropiadas. 😐'})

        # 🔠 Normaliza para quitar tildes (opcional pero útil)
        mensaje_limpio = ''.join(
            c for c in unicodedata.normalize('NFD', user_message)
            if unicodedata.category(c) != 'Mn'
        )

        # Si no es traducción ni insulto y no coincide con otras reglas
        # Pregunta abierta → Gemini
        contexto = (
        "Tu nombre es Missyfur, eres un asistente amigable que conversa con niños de forma natural, divertida y cálida. "
        "Responde con frases cortas, simpáticas y fáciles de entender.\n\n"
        f"Niño: {user_message}\nAsistente:"
        )
        response = gemini_model.generate_content(contexto)
    
        respuesta_gemini = response.text.strip()

        if respuesta_gemini:
            return jsonify({'reply': respuesta_gemini})

        # ➕ Todo lo demás lo responde Dialogflow
        session_client = dialogflow.SessionsClient()
        session = session_client.session_path(DIALOGFLOW_PROJECT_ID, SESSION_ID)

        text_input = TextInput(text=user_message, language_code=DIALOGFLOW_LANGUAGE_CODE)
        query_input = QueryInput(text=text_input)

        response = session_client.detect_intent(request={"session": session, "query_input": query_input})
        bot_reply = response.query_result.fulfillment_text

        return jsonify({'reply': bot_reply if bot_reply else "Lo siento, no entendí tu mensaje."})

    except Exception as e:
        print("❌ Error:", e)
        return jsonify({'reply': "Ocurrió un error al procesar tu mensaje. Intenta de nuevo."})

if __name__ == "__main__":
    app.run(debug=True)