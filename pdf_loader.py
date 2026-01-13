"""
PDF Loader - Извлечение текста из PDF (text-based и scanned)
"""

import os
from typing import List, Tuple, Optional
from pathlib import Path

# Глобальные переменные для переиспользования OCR readers
_ocr_reader = None
_paddle_ocr = None
_paddle_ocr_available = None
_easyocr_available = None

# Пробуем импортировать OCR библиотеки один раз на уровне модуля
# PaddleOCR может вызывать ошибки при повторной инициализации, поэтому используем try/except
try:
    from paddleocr import PaddleOCR
    _paddle_ocr_available = True
except (ImportError, RuntimeError):
    # RuntimeError может возникнуть если PaddleX уже инициализирован
    _paddle_ocr_available = False

try:
    import easyocr
    _easyocr_available = True
except ImportError:
    _easyocr_available = False


def is_text_based_pdf(pdf_path: str) -> bool:
    """Проверяет, является ли PDF text-based или scanned"""
    try:
        from pypdf import PdfReader
        reader = PdfReader(pdf_path)
        
        # Пробуем извлечь текст с первой страницы
        if len(reader.pages) > 0:
            text = reader.pages[0].extract_text()
            # Если извлекается достаточно текста - это text-based PDF
            return len(text.strip()) > 50
        return False
    except:
        return False


def extract_text_from_pdf(pdf_path: str) -> Tuple[str, bool]:
    """
    Извлекает текст из PDF
    Returns: (text, is_scanned)
    """
    pdf_path = str(pdf_path)
    
    # Сначала пробуем text-based извлечение
    if is_text_based_pdf(pdf_path):
        try:
            from pypdf import PdfReader
            reader = PdfReader(pdf_path)
            text_parts = []
            
            for page_num, page in enumerate(reader.pages, start=1):
                page_text = page.extract_text()
                if page_text.strip():
                    text_parts.append(f"--- Страница {page_num} ---\n{page_text}\n")
            
            full_text = "\n".join(text_parts)
            return full_text, False  # False = не scanned
        except Exception as e:
            print(f"Ошибка при text-based извлечении: {e}")
    
    # Если text-based не работает, используем OCR
    print(f"PDF '{pdf_path}' похоже scanned PDF, используем OCR...")
    return extract_text_with_ocr(pdf_path), True  # True = scanned


def extract_text_with_ocr(pdf_path: str) -> str:
    """Извлекает текст из scanned PDF с помощью OCR"""
    global _ocr_reader, _paddle_ocr, _paddle_ocr_available, _easyocr_available
    
    import pypdfium2 as pdfium
    import numpy as np
    
    # Пробуем использовать PaddleOCR (если доступен и еще не было ошибок)
    if _paddle_ocr_available and _paddle_ocr is not False:
        try:
            # Инициализируем PaddleOCR только один раз
            if _paddle_ocr is None:
                print("Инициализация PaddleOCR...")
                _paddle_ocr = PaddleOCR(use_angle_cls=True, lang='en', use_gpu=False)
            else:
                print("Используем существующий PaddleOCR...")
            
            pdf = pdfium.PdfDocument(pdf_path)
            text_parts = []
            
            for i in range(len(pdf)):
                page = pdf[i]
                image = page.render(scale=3).to_pil()
                img_np = np.array(image)
                
                # Выполняем OCR
                result = _paddle_ocr.ocr(img_np, cls=True)
                
                # Извлекаем текст
                page_text_lines = []
                if result and result[0]:
                    for line in result[0]:
                        if line and len(line) >= 2:
                            text = line[1][0]
                            page_text_lines.append(text)
                
                page_text = "\n".join(page_text_lines)
                if page_text.strip():
                    text_parts.append(f"--- Страница {i+1} ---\n{page_text}\n")
            
            pdf.close()
            return "\n".join(text_parts)
            
        except (RuntimeError, Exception) as e:
            # Если PaddleOCR не работает (например, из-за проблемы с инициализацией),
            # помечаем его как недоступный и переключаемся на EasyOCR
            print(f"Ошибка при использовании PaddleOCR: {e}")
            print("Переключаемся на EasyOCR...")
            _paddle_ocr = False  # Помечаем как недоступный
            # Продолжаем к EasyOCR
    
    # Пробуем использовать EasyOCR (если доступен)
    if _easyocr_available:
        try:
            # Инициализируем EasyOCR только один раз
            if _ocr_reader is None:
                print("Инициализация EasyOCR...")
                _ocr_reader = easyocr.Reader(['en', 'ru'], gpu=False)
            else:
                print("Используем существующий EasyOCR...")
            
            pdf = pdfium.PdfDocument(pdf_path)
            text_parts = []
            
            for i in range(len(pdf)):
                page = pdf[i]
                image = page.render(scale=3).to_pil()
                img_np = np.array(image)
                
                results = _ocr_reader.readtext(img_np)
                page_text_lines = [result[1] for result in results]
                page_text = "\n".join(page_text_lines)
                
                if page_text.strip():
                    text_parts.append(f"--- Страница {i+1} ---\n{page_text}\n")
            
            pdf.close()
            return "\n".join(text_parts)
            
        except Exception as e:
            raise Exception(f"Ошибка при использовании EasyOCR: {e}")
    
    # Если ни одна OCR библиотека не доступна
    raise Exception("OCR не доступен. Установите PaddleOCR или EasyOCR.")

