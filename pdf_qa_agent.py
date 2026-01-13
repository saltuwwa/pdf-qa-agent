"""
PDF QA Agent - Интеллектуальный агент для вопросов-ответов по PDF
Использует LangChain для RAG (Retrieval-Augmented Generation)
"""

import os
import sys
from pathlib import Path
from typing import List, Optional
from dotenv import load_dotenv

# Загрузка переменных окружения
load_dotenv()

# LangChain импорты
try:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    from langchain_openai import OpenAIEmbeddings, ChatOpenAI
    from langchain_community.vectorstores import FAISS
    # В LangChain 1.0+ chains перенесены в langchain-classic
    try:
        from langchain.chains import ConversationalRetrievalChain
        from langchain.memory import ConversationBufferMemory
    except ImportError:
        # Попытка импорта из langchain-classic
        from langchain_classic.chains import ConversationalRetrievalChain
        from langchain_classic.memory import ConversationBufferMemory
    from langchain_core.prompts import PromptTemplate
    from langchain_core.documents import Document
except ImportError as e:
    error_msg = f"⚠ Ошибка импорта LangChain: {e}\nУстановите: pip install langchain langchain-openai langchain-community langchain-classic faiss-cpu"
    print(error_msg, file=sys.stderr)
    import traceback
    traceback.print_exc(file=sys.stderr)
    # Не используем sys.exit(1) при импорте модуля - это прервет весь процесс
    # Вместо этого, исключение будет выброшено при попытке импорта
    raise ImportError(error_msg) from e

from pdf_loader import extract_text_from_pdf


class PDFQAAgent:
    """Интеллектуальный агент для вопросов-ответов по PDF документам"""
    
    def __init__(self, api_key: Optional[str] = None):
        """Инициализация агента"""
        if not api_key:
            api_key = os.getenv("OPENAI_API_KEY")
        
        if not api_key:
            raise ValueError("OPENAI_API_KEY не найден! Установите через .env или передайте напрямую")
        
        self.api_key = api_key
        
        # Инициализация LLM
        self.llm = ChatOpenAI(
            model="gpt-4o",
            temperature=0.1,
            openai_api_key=api_key
        )
        
        # Инициализация embeddings
        self.embeddings = OpenAIEmbeddings(openai_api_key=api_key)
        
        # Векторная база данных
        self.vectorstore = None
        
        # Цепочка для вопросов-ответов
        self.qa_chain = None
        
        # Память для диалога
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True,
            output_key="answer"
        )
        
        print("✓ PDF QA Agent инициализирован")
    
    def load_pdf(self, pdf_path: str):
        """Загружает и индексирует PDF документ"""
        pdf_path = Path(pdf_path)
        
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF файл не найден: {pdf_path}")
        
        print(f"Загрузка PDF: {pdf_path.name}")
        
        # Извлекаем текст
        text, is_scanned = extract_text_from_pdf(str(pdf_path))
        
        if not text or len(text.strip()) < 50:
            raise ValueError(f"Не удалось извлечь текст из PDF. Возможно, документ поврежден или пустой.")
        
        print(f"✓ Текст извлечен ({'OCR' if is_scanned else 'text-based'})")
        print(f"  Длина текста: {len(text)} символов")
        
        # Разбиваем текст на чанки
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,  # Размер чанка
            chunk_overlap=200,  # Перекрытие между чанками
            length_function=len,
        )
        
        chunks = text_splitter.split_text(text)
        print(f"✓ Текст разбит на {len(chunks)} чанков")
        
        # Создаем векторную базу данных
        print("Создание векторной базы данных...")
        try:
            self.vectorstore = FAISS.from_texts(
                texts=chunks,
                embedding=self.embeddings
            )
        except Exception as e:
            # Альтернативный способ создания
            documents = [Document(page_content=chunk) for chunk in chunks]
            self.vectorstore = FAISS.from_documents(
                documents=documents,
                embedding=self.embeddings
            )
        print("✓ Векторная база данных создана")
        
        # Настройка промпта
        template = """Используй следующие фрагменты документа для ответа на вопрос.
Если ты не знаешь ответа, просто скажи, что не знаешь, не пытайся придумать ответ.
Используй максимум три предложения и будь краток.

Контекст: {context}

Вопрос: {question}

Полезный ответ:"""
        
        QA_PROMPT = PromptTemplate(
            template=template,
            input_variables=["context", "question"]
        )
        
        # Создаем цепочку для вопросов-ответов
        self.qa_chain = ConversationalRetrievalChain.from_llm(
            llm=self.llm,
            retriever=self.vectorstore.as_retriever(
                search_kwargs={"k": 3}  # Берем 3 самых релевантных чанка
            ),
            memory=self.memory,
            combine_docs_chain_kwargs={"prompt": QA_PROMPT},
            return_source_documents=True,
            verbose=False
        )
        
        print("✓ Цепочка RAG настроена")
    
    def ask(self, question: str) -> dict:
        """Задает вопрос агенту"""
        if not self.qa_chain:
            raise ValueError("PDF не загружен! Сначала вызовите load_pdf()")
        
        print(f"\nВопрос: {question}")
        print("Обработка...")
        
        try:
            result = self.qa_chain.invoke({"question": question})
            
            answer = result.get("answer", "Не удалось получить ответ")
            source_docs = result.get("source_documents", [])
            
            return {
                "answer": answer,
                "sources": [doc.page_content[:200] + "..." for doc in source_docs[:2]]
            }
        
        except Exception as e:
            return {
                "answer": f"Ошибка при обработке вопроса: {str(e)}",
                "sources": []
            }
    
    def clear_memory(self):
        """Очищает память диалога"""
        self.memory.clear()
        print("✓ Память диалога очищена")


def main():
    """Пример использования"""
    import sys
    
    if len(sys.argv) < 2:
        print("Использование: python pdf_qa_agent.py <path_to_pdf>")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    
    # Создаем агента
    agent = PDFQAAgent()
    
    # Загружаем PDF
    agent.load_pdf(pdf_path)
    
    # Интерактивный режим
    print("\n" + "="*60)
    print("PDF QA Agent готов! Задавайте вопросы.")
    print("Для выхода введите 'quit' или 'exit'")
    print("="*60 + "\n")
    
    while True:
        question = input("\nВаш вопрос: ").strip()
        
        if question.lower() in ['quit', 'exit', 'выход']:
            print("До свидания!")
            break
        
        if not question:
            continue
        
        result = agent.ask(question)
        print(f"\nОтвет: {result['answer']}")
        
        if result['sources']:
            print("\nИсточники:")
            for i, source in enumerate(result['sources'], 1):
                print(f"  {i}. {source}")


if __name__ == "__main__":
    main()

