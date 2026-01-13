"""
Streamlit веб-приложение для PDF QA Agent
Улучшенная версия с прогресс-баром и красивым интерфейсом
"""

import streamlit as st
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import time

# Настройка страницы (должна быть первой)
st.set_page_config(
    page_title="PDF QA Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Кастомные CSS стили
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        color: #64748b;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    .feature-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 1rem;
        color: white;
        margin: 1rem 0;
    }
    .stat-box {
        background: #f8fafc;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #667eea;
        margin: 0.5rem 0;
    }
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    }
    .status-info {
        background: #e0e7ff;
        border-left: 4px solid #667eea;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .status-success {
        background: #d1fae5;
        border-left: 4px solid #10b981;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

load_dotenv()

# Импорт агента с обработкой ошибок
try:
    from pdf_qa_agent import PDFQAAgent
    from pdf_loader import extract_text_from_pdf
except ImportError as e:
    st.error(f"❌ Ошибка импорта модулей: {e}")
    st.error("Проверьте, что все зависимости установлены: pip install langchain langchain-openai langchain-community faiss-cpu")
    import traceback
    st.code(traceback.format_exc())
    st.stop()
except Exception as e:
    st.error(f"❌ Ошибка при загрузке модулей: {e}")
    import traceback
    st.code(traceback.format_exc())
    st.stop()

# Заголовок с градиентом
st.markdown('<p class="main-header">🤖 PDF QA Agent</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Интеллектуальный агент для вопросов-ответов по PDF документам</p>', unsafe_allow_html=True)

# Инициализация session state
if "agent" not in st.session_state:
    st.session_state.agent = None
    st.session_state.pdf_loaded = False
    st.session_state.pdf_name = None
    st.session_state.messages = []

# Sidebar для загрузки PDF
with st.sidebar:
    st.markdown("### 📁 Загрузка документа")
    st.markdown("---")
    
    uploaded_file = st.file_uploader(
        "Выберите PDF файл",
        type=["pdf"],
        help="Поддерживаются text-based PDF и scanned PDF (с OCR)"
    )
    
    if uploaded_file is not None:
        # Показываем информацию о файле
        file_size = len(uploaded_file.getvalue()) / 1024  # KB
        st.info(f"📄 **Файл:** {uploaded_file.name}\n💾 **Размер:** {file_size:.1f} KB")
        
        # Сохраняем файл временно
        pdf_path = Path("temp_uploaded.pdf")
        with open(pdf_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        if st.button("🚀 Загрузить и проиндексировать", type="primary", use_container_width=True):
            try:
                # Проверяем API ключ
                api_key = os.getenv("OPENAI_API_KEY")
                if not api_key:
                    st.error("❌ OPENAI_API_KEY не найден! Добавьте в .env файл")
                else:
                    # Контейнер для прогресса
                    progress_placeholder = st.empty()
                    
                    with progress_placeholder.container():
                        st.markdown("### ⚙️ Процесс обработки")
                        progress_bar = st.progress(0)
                        status_text = st.empty()
                        
                        # Этап 1: Инициализация
                        status_text.info("🔧 **Инициализация агента...**")
                        progress_bar.progress(5)
                        time.sleep(0.3)
                        
                        st.session_state.agent = PDFQAAgent(api_key=api_key)
                        status_text.success("✅ **Агент инициализирован**")
                        progress_bar.progress(10)
                        
                        # Этап 2: Получение информации о PDF
                        status_text.info("📖 **Анализ PDF документа...**")
                        progress_bar.progress(15)
                        
                        try:
                            import pypdfium2 as pdfium
                            pdf = pdfium.PdfDocument(str(pdf_path))
                            num_pages = len(pdf)
                            pdf.close()
                            status_text.info(f"📖 **Чтение PDF: {num_pages} страниц...**")
                        except:
                            status_text.info("📖 **Чтение PDF документа...**")
                        
                        # Этап 3: Извлечение текста
                        progress_bar.progress(20)
                        text, is_scanned = extract_text_from_pdf(str(pdf_path))
                        
                        doc_type = "OCR (отсканированный документ)" if is_scanned else "Text-based (текстовый документ)"
                        status_text.success(f"✅ **Текст извлечен** ({doc_type})")
                        progress_bar.progress(35)
                        
                        # Этап 4: Разбиение на чанки
                        status_text.info("✂️ **Разбиение текста на фрагменты...**")
                        progress_bar.progress(40)
                        
                        from langchain_text_splitters import RecursiveCharacterTextSplitter
                        text_splitter = RecursiveCharacterTextSplitter(
                            chunk_size=1000,
                            chunk_overlap=200,
                            length_function=len,
                        )
                        chunks = text_splitter.split_text(text)
                        status_text.success(f"✅ **Текст разбит на {len(chunks)} фрагментов**")
                        progress_bar.progress(50)
                        
                        # Этап 5: Создание эмбеддингов (самый долгий этап)
                        status_text.info(f"🧠 **Создание векторных представлений ({len(chunks)} фрагментов)...**")
                        status_text.info("⏳ Это может занять 1-3 минуты, пожалуйста, подождите...")
                        progress_bar.progress(55)
                        
                        # Загружаем PDF (это займет время на создание эмбеддингов)
                        # Мы уже извлекли текст, но load_pdf делает это снова и создает эмбеддинги
                        # Для оптимизации можно было бы передать уже извлеченный текст,
                        # но для простоты оставляем как есть
                        st.session_state.agent.load_pdf(str(pdf_path))
                        
                        progress_bar.progress(95)
                        status_text.success("✅ **Векторная база данных создана**")
                        
                        # Финальный этап
                        progress_bar.progress(100)
                        time.sleep(0.3)
                        status_text.success("🎉 **Документ успешно проиндексирован!**")
                    
                    # Очищаем контейнер прогресса через небольшую задержку
                    time.sleep(1)
                    progress_placeholder.empty()
                    
                    st.session_state.pdf_loaded = True
                    st.session_state.pdf_name = uploaded_file.name
                    st.session_state.messages = []
                    
                    st.success(f"🎉 Документ '{uploaded_file.name}' готов к использованию!")
                    
                    # Запускаем конфетти (если доступно)
                    try:
                        st.balloons()
                    except:
                        pass
                    
                    st.rerun()
            
            except Exception as e:
                st.error(f"❌ Ошибка при загрузке PDF: {str(e)}")
                import traceback
                with st.expander("Детали ошибки"):
                    st.code(traceback.format_exc())
    
    st.markdown("---")
    
    if st.session_state.pdf_loaded:
        st.markdown("### 📊 Статистика")
        st.markdown(f"""
        <div class="stat-box">
            <strong>📄 Документ:</strong><br>
            {st.session_state.pdf_name}
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("🔄 Очистить память диалога", use_container_width=True):
            if st.session_state.agent:
                st.session_state.agent.clear_memory()
                st.session_state.messages = []
                st.success("✅ Память диалога очищена!")
                st.rerun()

# Основная область чата
if st.session_state.pdf_loaded:
    # Показываем историю сообщений
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            # Показываем источники, если они есть в сообщении
            if "sources" in message and message["sources"]:
                with st.expander("📚 Источники"):
                    for i, source in enumerate(message["sources"], 1):
                        st.markdown(f"**{i}.** {source[:400]}...")
    
    # Ввод вопроса
    if prompt := st.chat_input("Задайте вопрос о документе..."):
        # Добавляем вопрос пользователя
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Получаем ответ
        with st.chat_message("assistant"):
            with st.spinner("🔍 Ищу информацию в документе..."):
                try:
                    result = st.session_state.agent.ask(prompt)
                    answer = result.get("answer", "Не удалось получить ответ")
                    
                    st.markdown(answer)
                    
                    # Показываем источники
                    sources = result.get("sources", [])
                    if sources:
                        with st.expander("📚 Источники (фрагменты документа)"):
                            for i, source in enumerate(sources, 1):
                                st.markdown(f"""
                                <div style="background-color: #f8fafc; padding: 1rem; border-radius: 0.5rem; margin: 0.5rem 0; border-left: 3px solid #667eea;">
                                    <strong>Фрагмент {i}:</strong><br>
                                    {source[:500]}...
                                </div>
                                """, unsafe_allow_html=True)
                    
                    # Добавляем ответ в историю
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources if sources else []
                    })
                
                except Exception as e:
                    error_msg = f"❌ Ошибка: {str(e)}"
                    st.error(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})

else:
    # Приветственный экран
    st.markdown("""
    <div style="text-align: center; padding: 2rem 0;">
        <h2 style="color: #64748b; margin-bottom: 2rem;">👈 Загрузите PDF файл в боковой панели, чтобы начать</h2>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="feature-card">
            <h3>📄 Загрузка PDF</h3>
            <ul style="margin: 0; padding-left: 1.5rem;">
                <li>Text-based PDF</li>
                <li>Scanned PDF (с OCR)</li>
                <li>Любой размер документа</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="feature-card">
            <h3>💬 Интеллектуальные ответы</h3>
            <ul style="margin: 0; padding-left: 1.5rem;">
                <li>Поиск по всему документу</li>
                <li>Контекстные ответы</li>
                <li>Ссылки на источники</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-card">
            <h3>🧠 Память диалога</h3>
            <ul style="margin: 0; padding-left: 1.5rem;">
                <li>Контекст предыдущих вопросов</li>
                <li>Уточняющие вопросы</li>
                <li>Продолжение диалога</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="feature-card">
            <h3>📚 Прозрачность</h3>
            <ul style="margin: 0; padding-left: 1.5rem;">
                <li>Показ источников ответов</li>
                <li>Фрагменты документа</li>
                <li>Полная трассируемость</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.info("💡 **Совет:** После загрузки документа задайте любой вопрос о его содержимом, и агент найдет релевантную информацию!")
