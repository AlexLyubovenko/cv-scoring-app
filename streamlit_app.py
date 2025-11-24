# streamlit_app.py
import streamlit as st
from openai import OpenAI
from parse_hh import get_html, extract_vacancy_data, extract_resume_data

# --- ВАЖНО ---
# Код ожидает найти API-ключ в Streamlit Secrets.
# Убедись, что добавил ключ в Streamlit Cloud Secrets или в .streamlit/secrets.toml
# для локальной разработки.
try:
    # Используем st.secrets для получения API-ключа
    client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])
except KeyError:
    st.error("API-ключ OpenAI не найден. Пожалуйста, добавьте его в Streamlit Secrets.")
    st.stop() # Останавливаем выполнение, если ключ не найден

# --- ВРЕМЕННО ДЛЯ ТЕСТИРОВАНИЯ ЛОКАЛЬНО ---
# Замени 'your_actual_api_key_here' на свой реальный ключ
#client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])
#client = OpenAI(api_key=api_key)
# --- КОНЕЦ ВРЕМЕННОГО БЛОКА ---

SYSTEM_PROMPT = """
Проскорь кандидата, насколько он подходит для данной вакансии.
Сначала напиши короткий анализ, который будет пояснять оценку.
Отдельно оцени качество заполнения резюме (понятно ли, с какими задачами сталкивался кандидат и каким образом их решал?). Эта оценка должна учитываться при выставлении финальной оценки - нам важно нанимать таких кандидатов, которые могут рассказать про свою работу
Потом представь результат в виде оценки от 1 до 10.
""".strip()

def request_gpt(system_prompt, user_prompt):
    """Отправляет запрос к OpenAI GPT и возвращает ответ."""
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini", # Или другая модель, если хочешь
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=1000,
            temperature=0, # Для более детерминированного ответа
        )
        return response.choices[0].message.content
    except Exception as e:
        st.error(f"Ошибка при запросе к OpenAI API: {e}")
        return "Ошибка при получении ответа от GPT."

# --- Интерфейс Streamlit ---
st.title('CV Scoring App')

# Поля ввода для ссылок
job_url = st.text_input('Введите ссылку на вакансию')
resume_url = st.text_input('Введите ссылку на резюме')

if st.button("Проанализировать соответствие"):
    if not job_url or not resume_url:
        st.error("Пожалуйста, введите обе ссылки.")
    else:
        with st.spinner("Парсим данные и отправляем в GPT..."):
            try:
                # 1. Получаем HTML
                job_html_response = get_html(job_url)
                resume_html_response = get_html(resume_url)

                # 2. Извлекаем данные
                job_text = extract_vacancy_data(job_html_response.text)
                resume_text = extract_resume_data(resume_html_response.text)

                # 3. Формируем промпт
                prompt = f"# ВАКАНСИЯ\n{job_text}\n\n# РЕЗЮМЕ\n{resume_text}"

                # 4. Отправляем в GPT
                response = request_gpt(SYSTEM_PROMPT, prompt)

                # 5. Отображаем результат
                st.subheader("📊 Результат анализа:")
                st.markdown(response)

            except Exception as e:
                st.error(f"Произошла ошибка при обработке: {e}")
                st.error(f"Детали: {str(e)}")
