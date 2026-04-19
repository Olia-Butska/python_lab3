import re
import asyncio
import time
from googletrans import Translator, LANGUAGES

# Ініціалізація синхронного перекладача
translator_sync = Translator()



def LangDetect(txt):
    try:
        result = translator_sync.detect(txt)
        return result.lang, result.confidence
    except Exception as e:
        return "error", 0

def CodeLang(lang):
    lang = lang.lower().strip()
    # Якщо введено код (наприклад, 'fr'), повертаємо назву ('French')
    if lang in LANGUAGES:
        return LANGUAGES[lang].capitalize()
    # Якщо введено назву (наприклад, 'french'), повертаємо код ('fr')
    for code, name in LANGUAGES.items():
        if name.lower() == lang:
            return code
    return "Error"

def TransLate(text, lang):
    try:
        # Переконуємось, що передаємо код мови (fr), а не назву (French)
        target = lang if lang in LANGUAGES else CodeLang(lang)
        result = translator_sync.translate(text, dest=target)
        return result.text
    except Exception as e:
        return f"Error: {e}"

# --- Асинхронні функції (п. 3.4.2) ---

async def translate_async(text_list, target_lang):
    loop = asyncio.get_event_loop()
    # Створюємо список завдань, запускаючи синхронний TransLate в окремих потоках
    tasks = [
        loop.run_in_executor(None, TransLate, sentence, target_lang)
        for sentence in text_list
    ]
    # Чекаємо на завершення всіх завдань одночасно
    return await asyncio.gather(*tasks)

# --- Основна програма ---

def main():
    file_name = "steve.txt"
    target_language = "French" 
    
    try:
        with open(file_name, 'r', encoding='utf-8') as f:
            full_text = f.read()
        
        # Розбиття на речення
        TxtList = re.split(r'(?<=[.!?]) +', full_text.strip())
        
    except FileNotFoundError:
        print(f"Помилка: Файл {file_name} не знайдено!")
        return
    except Exception as e:
        print(f"Помилка при читанні файлу: {e}")
        return

    # Вивід інформації (п. 3.5)
    print(f"Файл: {file_name}")
    print(f"Кількість символів: {len(full_text)}")
    print(f"Кількість речень: {len(TxtList)}")
    
    # Визначення мови оригіналу
    orig_lang_code, confidence = LangDetect(full_text)
    orig_lang_name = CodeLang(orig_lang_code)
    print(f"Оригінальна мова: {orig_lang_name} ({orig_lang_code}), Confidence: {confidence}")
    print(f"\nОригінальний текст:\n{full_text}\n")
    
    # Визначаємо код мови для перекладу (fr)
    target_code = target_language if target_language in LANGUAGES else CodeLang(target_language)
    if target_code == "Error":
        print("Помилка: Невірна мова перекладу!")
        return
        
    print(f"Мова перекладу: {CodeLang(target_code)} (код: {target_code})")

    # --- 3.4.1 Синхронний переклад ---
    print("Запуск синхронного перекладу...")
    start_sync = time.perf_counter()
    sync_translations = []
    for sentence in TxtList:
        sync_translations.append(TransLate(sentence, target_code))
    end_sync = time.perf_counter()
    sync_time = end_sync - start_sync

    # --- 3.4.2 Асинхронний переклад ---
    print("Запуск асинхронного перекладу...")
    start_async = time.perf_counter()
    try:
        async_translations = asyncio.run(translate_async(TxtList, target_code))
    except Exception as e:
        print(f"Асинхронна помилка: {e}")
        async_translations = ["Помилка перекладу"]
    end_async = time.perf_counter()
    async_time = end_async - start_async

    # Фінальний вивід
    print("-" * 50)
    print("ПЕРЕКЛАД ТЕКСТУ (Французька):")
    print(" ".join(async_translations)) 
    print("-" * 50)
    print(f"Час синхронного виконання (3.4.1): {sync_time:.4f} сек")
    print(f"Час асинхронного виконання (3.4.2): {async_time:.4f} сек")

if __name__ == "__main__":
    main()