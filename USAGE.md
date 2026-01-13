# Инструкция по использованию PDF QA Agent

## Установка зависимостей

```bash
cd task5
pip install -r requirements.txt
```

Или минимальная установка:

```bash
pip install langchain langchain-openai langchain-community faiss-cpu openai python-dotenv streamlit pypdf
```

## Настройка

1. Создайте файл `.env` в папке `task5` (или скопируйте из родительской папки):
```
OPENAI_API_KEY=your_api_key_here
```

## Использование

### Вариант 1: Веб-интерфейс (Streamlit) - РЕКОМЕНДУЕТСЯ

```bash
streamlit run app.py
```

Откроется браузер с интерфейсом, где можно:
- Загрузить PDF файл
- Задавать вопросы
- Видеть историю диалога

### Вариант 2: Консольная версия

```bash
python pdf_qa_agent.py path/to/document.pdf
```

Интерактивный режим в терминале.

### Вариант 3: Использование как библиотека

```python
from pdf_qa_agent import PDFQAAgent

# Создаем агента
agent = PDFQAAgent()

# Загружаем PDF
agent.load_pdf("document.pdf")

# Задаем вопрос
result = agent.ask("Что говорится в документе о...?")
print(result["answer"])
```

## Поддерживаемые типы PDF

1. **Text-based PDF** - обычные PDF с текстом
   - Использует `pypdf` для извлечения текста
   - Быстро и точно

2. **Scanned PDF** - отсканированные документы
   - Использует OCR (PaddleOCR или EasyOCR)
   - Требует больше времени
   - Автоматически определяется

## Возможности

- ✅ Извлечение текста из text-based и scanned PDF
- ✅ Автоматическое определение типа PDF
- ✅ Векторный поиск релевантной информации
- ✅ Генерация ответов через GPT-4
- ✅ Память диалога (контекст предыдущих вопросов)
- ✅ Показ источников (какие фрагменты использовались)
- ✅ Красивый веб-интерфейс (Streamlit)

## Стоимость

- OpenAI Embeddings: ~$0.0001 за 1K токенов
- GPT-4o: ~$0.005 за 1K токенов input, ~$0.015 за 1K токенов output

Для документа на ~10 страниц и нескольких вопросов: примерно $0.01-0.05.

