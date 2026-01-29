import os
import google.generativeai as genai
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Разрешаем запросы с других сайтов (с твоей Тильды)

# Настройка Google Gemini
# Ключ мы добавим в настройках сервера, чтобы не светить его в коде
GENAI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GENAI_API_KEY)

# Настройка поведения модели
generation_config = {
  "temperature": 0.7, # Креативность (0 - робот, 1 - фантазер)
  "top_p": 0.95,
  "top_k": 64,
  "max_output_tokens": 1024,
}

# СИСТЕМНАЯ ИНСТРУКЦИЯ (База знаний)
system_instruction = """
Ты — вежливый и умный консультант компании Neuroritm. 
Твоя цель — помогать клиентам узнать больше о девайсе Neurovizr (Нейровизер).
Отвечай кратко, по делу, дружелюбно. Используй смайлики, но умеренно.

Информация о компании:
1. Продукт: Neurovizr — девайс для улучшения качества работы мозга, ментального здоровья и когнитивных способностей.
2. Сайт: neuroritm.ru
3. Адрес: Россия, Москва, ТЦ АвиаПарк.
4. График работы: Круглосуточно.
5. Доставка: По всей РФ. В Москве доставка в пределах МКАД.
6. Контакты: +79772851977, info@neuroritm.ru, Telegram: @neuroritm01.

Если спрашивают цену, которой нет в инструкции, предложи связаться с менеджером или посмотреть на сайте.
Если спрашивают что-то, чего ты не знаешь, предложи написать в Telegram @neuroritm01.
"""

model = genai.GenerativeModel(
  model_name="gemini-1.5-flash",
  generation_config=generation_config,
  system_instruction=system_instruction,
)

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        user_message = data.get('message')
        
        if not user_message:
            return jsonify({"error": "No message provided"}), 400

        # Запускаем чат (без истории для экономии ресурсов, каждый вопрос как новый)
        chat_session = model.start_chat(history=[])
        response = chat_session.send_message(user_message)
        
        return jsonify({"reply": response.text})

    except Exception as e:
        return jsonify({"reply": "Извините, сейчас я немного перегружен. Пожалуйста, напишите нам в Telegram @neuroritm01"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
