# Быстрый старт PDF QA Agent

## Минимальная установка (только необходимое)

```bash
pip install langchain langchain-openai langchain-community faiss-cpu openai python-dotenv streamlit pypdf pypdfium2
```

Для scanned PDF добавьте (выберите один):
```bash
pip install easyocr
# или
pip install paddleocr paddlepaddle
```

## Настройка

1. Убедитесь, что есть `.env` файл в родительской папке (или создайте в task5):
```
OPENAI_API_KEY=your_api_key_here
```

## Запуск

### Веб-интерфейс (рекомендуется):

```bash
cd task5
streamlit run app.py
```

### Консольная версия:

```bash
cd task5
python pdf_qa_agent.py path/to/document.pdf
```

## Структура проекта

```
task5/
├── pdf_loader.py      # Извлечение текста из PDF (text-based + OCR)
├── pdf_qa_agent.py    # Основной агент (LangChain RAG)
├── app.py             # Streamlit веб-интерфейс
├── requirements.txt   # Зависимости
└── README.md          # Документация
```

## Пример использования

1. Запустите `streamlit run app.py`
2. Загрузите PDF файл через интерфейс
3. Задавайте вопросы
4. Получайте ответы на основе документа!

## Важно

- Для text-based PDF: использует pypdf (быстро)
- Для scanned PDF: использует OCR (медленнее, но работает)
- Память диалога: агент помнит контекст предыдущих вопросов
- Reasoning: встроено в GPT-4

