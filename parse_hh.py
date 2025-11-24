# parse_hh.py
import requests
from bs4 import BeautifulSoup


def get_html(url: str) -> requests.Response:
    """Получает HTML-код страницы по URL."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36"
    }
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()  # Проверяет, успешен ли запрос (200 OK)
        return response
    except requests.exceptions.RequestException as e:
        print(f"Ошибка при запросе к {url}: {e}")
        raise  # Передаём ошибку дальше, чтобы обработать в основном приложении


def extract_vacancy_data(html: str) -> str:
    """Извлекает данные из HTML-кода страницы вакансии и возвращает строку в формате Markdown."""
    soup = BeautifulSoup(html, 'html.parser')

    # Вспомогательная функция для безопасного извлечения текста
    def safe_text(selector, attrs=None):
        el = soup.find(selector, attrs or {})
        return el.text.strip() if el else "Не указано"

    # Извлечение основной информации
    title = safe_text('h1')
    company = safe_text('a', {'data-qa': 'vacancy-company-name'})
    salary = safe_text('span', {'data-qa': 'vacancy-salary'})

    # Извлечение описания вакансии
    description_section = soup.find('div', {'data-qa': 'vacancy-description'})
    description = description_section.get_text(
        separator="\n").strip() if description_section else "Описание отсутствует"

    # Формирование строки Markdown
    markdown = f"# {title}\n\n"
    markdown += f"**Компания:** {company}\n\n"
    markdown += f"**Зарплата:** {salary}\n\n"
    markdown += f"## Описание вакансии\n\n{description}\n"

    return markdown.strip()


def extract_resume_data(html: str) -> str:
    """Извлекает данные из HTML-кода страницы резюме и возвращает строку в формате Markdown."""
    soup = BeautifulSoup(html, 'html.parser')

    # Вспомогательная функция для безопасного извлечения текста
    def safe_text(selector, **kwargs):
        el = soup.find(selector, kwargs)
        return el.text.strip() if el else "Не указано"

    # Извлечение основной информации
    name = safe_text('h2', data_qa='bloko-header-1')
    gender_age = safe_text('p')  # Элемент может быть не уникальным, но часто содержит возраст
    location = safe_text('span', data_qa='resume-personal-address')
    job_title = safe_text('span', data_qa='resume-block-title-position')
    job_status = safe_text('span', data_qa='job-search-status')  # Например, "Не ищу работу"

    # Извлечение опыта работы
    experiences = []
    experience_section = soup.find('div', {'data-qa': 'resume-block-experience'})
    if experience_section:
        experience_items = experience_section.find_all('div', class_='resume-block-item-gap')
        for item in experience_items:
            try:
                # Извлечение периода (например, "Октябрь 2020 – Июнь 2023 (2 года 9 месяцев)")
                period_div = item.find('div', class_='bloko-column_s-2')
                duration_span = item.find('div', class_='bloko-text')
                period = period_div.text.strip() if period_div else "Период не указан"
                if duration_span:
                    duration = duration_span.text.strip()
                    period = period.replace(duration, f" ({duration})")

                company = item.find('div', class_='bloko-text_strong').text.strip()
                position = item.find('div', {'data-qa': 'resume-block-experience-position'}).text.strip()
                description_div = item.find('div', {'data-qa': 'resume-block-experience-description'})
                description = description_div.text.strip() if description_div else "Описание отсутствует"

                experiences.append(f"**{period}**\n\n*{company}*\n\n**{position}**\n\n{description}\n")
            except AttributeError:
                # Если какой-то элемент не найден, пропускаем этот блок опыта
                continue

    # Извлечение ключевых навыков
    skills = []
    skills_section = soup.find('div', {'data-qa': 'skills-table'})
    if skills_section:
        skills = [tag.text.strip() for tag in skills_section.find_all('span', {'data_qa': 'bloko-tag__text'})]

    # Формирование строки Markdown
    markdown = f"# {name}\n\n"
    markdown += f"**{gender_age}**\n\n"
    markdown += f"**Местоположение:** {location}\n\n"
    markdown += f"**Желаемая должность:** {job_title}\n\n"
    markdown += f"**Статус поиска:** {job_status}\n\n"
    markdown += "## Опыт работы\n\n"
    markdown += "\n".join(experiences) if experiences else "Опыт работы не указан.\n\n"
    markdown += "\n## Ключевые навыки\n\n"
    markdown += ", ".join(skills) if skills else "Навыки не указаны.\n"

    return markdown.strip()

# --- Тестирование функций (необязательно, можно удалить после проверки) ---
# Пример вызова (замените URL на реальные, если тестируете отдельно):
# url = "https://example.com/resume"
# html_content = get_html(url).text
# print(extract_resume_data(html_content))