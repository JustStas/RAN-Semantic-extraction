"""
Модуль engine.py - Основной движок для обработки документов и извлечения характеристик

Этот модуль содержит три различных режима обработки документов Word (.docx):

РЕЖИМ 1 (process_files_mode1):
- Индивидуальная обработка каждого файла
- Каждый документ отправляется в ИИ отдельно
- Подходит для детального анализа отдельных документов
- Более медленный, но дает детальные результаты

РЕЖИМ 2 (process_files_mode2):
- Пакетная обработка всех файлов одновременно
- Все документы объединяются в один запрос к ИИ
- Позволяет ИИ анализировать связи между документами
- Быстрее, но может потерять детали отдельных документов

РЕЖИМ 3 (process_files_mode3):
- Гибридный двухэтапный подход
- Сначала применяется режим 1, затем результаты рафинируются через режим 2
- Сочетает преимущества обоих подходов
- Наиболее качественный, но самый медленный

Все режимы сохраняют результаты в папку 'outputs' с временными метками.
Логирование ведется как в файл 'app.log', так и в консоль.

Автор: [Автор]
Дата создания: [Дата]
Версия: 1.0
"""

import logging
import os
from datetime import datetime

import docx
from tqdm.auto import tqdm

from helpers import get_eval, get_input_files, print_to_file
from models import (
    Characteristic,
    Characteristics,
    CharacteristicsWithFileName,
    MultipleCharacteristicsWithFileName,
)
from prompts import get_prompt

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("app.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)


def process_files_mode1(
    inputs_dir: str = "inputs_v2",
    num_characteristics: int = 50,
    num_words_per_characteristic: int = 5,
):
    """
    Обрабатывает файлы в режиме 1 - индивидуальная обработка каждого файла.

    Режим 1: Каждый документ обрабатывается отдельно с использованием ИИ для извлечения характеристик.

    Args:
        inputs_dir (str): Папка с входными docx файлами
        num_characteristics (int): Количество характеристик для извлечения
        num_words_per_characteristic (int): Количество слов на характеристику

    Returns:
        dict: Словарь с характеристиками для каждого файла
    """
    logging.info("=== ЗАПУСК РЕЖИМА 1: Индивидуальная обработка файлов ===")
    logging.info(f"Папка входных данных: {inputs_dir}")
    logging.info(f"Количество характеристик: {num_characteristics}")
    logging.info(f"Слов на характеристику: {num_words_per_characteristic}")

    # Генерируем имя выходного файла с временной меткой
    file_name = f"{datetime.now().strftime('%Y-%m-%d__%H-%M-%S')}_Option1.txt"
    logging.info(f"Имя выходного файла: {file_name}")

    # Получаем список входных файлов
    input_files = get_input_files(inputs_dir)
    logging.info(f"Найдено файлов для обработки: {len(input_files)}")
    logging.debug(f"Список файлов: {input_files}")

    # Инициализируем словарь для результатов
    characteristics_dict = {}

    # Получаем промпт для режима 1
    prompt = get_prompt(
        1,
        num_characteristics=num_characteristics,
        num_words_per_characteristic=num_words_per_characteristic,
    )
    logging.info("Промпт для ИИ успешно получен")

    # Обрабатываем каждый файл индивидуально
    for file in tqdm(input_files, desc="Обработка файлов"):
        logging.info(f"Начинаем обработку файла: {file}")
        input_path = f"{inputs_dir}/{file}"

        try:
            # Читаем docx файл
            logging.debug(f"Чтение файла: {input_path}")
            doc = docx.Document(input_path)

            # Извлекаем текст из docx файла
            text = ""
            paragraph_count = 0
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
                paragraph_count += 1

            logging.info(
                f"Извлечено параграфов: {paragraph_count}, символов: {len(text)}"
            )

            # Отправляем текст на обработку ИИ
            logging.info(f"Отправка текста на обработку ИИ для файла: {file}")
            res = get_eval(text, prompt)
            characteristics_dict[file] = res

            logging.info(
                f"Файл {file} успешно обработан, получено характеристик: {len(res.characteristics)}"
            )

        except Exception as e:
            logging.error(f"Ошибка при обработке файла {file}: {str(e)}")
            raise

    # Сохраняем результаты в файл
    logging.info("Сохранение результатов в файл...")
    print_to_file(file_name, characteristics_dict)
    logging.info(f"Результаты успешно сохранены в: outputs/{file_name}")

    logging.info(
        f"=== РЕЖИМ 1 ЗАВЕРШЕН: Обработано {len(characteristics_dict)} файлов ==="
    )
    return characteristics_dict


def process_files_mode2(
    inputs_dir: str = "inputs_v2",
    num_characteristics: int = 10,
    num_words_per_characteristic: int = 3,
):
    """
    Обрабатывает файлы в режиме 2 - пакетная обработка всех файлов одновременно.

    Режим 2: Все документы объединяются в один большой текст и обрабатываются ИИ за один запрос.
    Это позволяет ИИ анализировать связи между документами и создавать более согласованные характеристики.

    Args:
        inputs_dir (str): Папка с входными docx файлами
        num_characteristics (int): Количество характеристик для извлечения
        num_words_per_characteristic (int): Количество слов на характеристику

    Returns:
        dict: Словарь с характеристиками для каждого файла
    """
    logging.info("=== ЗАПУСК РЕЖИМА 2: Пакетная обработка файлов ===")
    logging.info(f"Папка входных данных: {inputs_dir}")
    logging.info(f"Количество характеристик: {num_characteristics}")
    logging.info(f"Слов на характеристику: {num_words_per_characteristic}")

    # Генерируем имя выходного файла с временной меткой
    file_name = f"{datetime.now().strftime('%Y-%m-%d__%H-%M-%S')}_Option2.txt"
    logging.info(f"Имя выходного файла: {file_name}")

    # Получаем список входных файлов
    input_files = get_input_files(inputs_dir)
    logging.info(f"Найдено файлов для обработки: {len(input_files)}")
    logging.debug(f"Список файлов: {input_files}")

    # Инициализируем словарь для результатов
    characteristics_dict = {}

    # Получаем промпт для режима 2
    prompt = get_prompt(
        2,
        num_characteristics=num_characteristics,
        num_words_per_characteristic=num_words_per_characteristic,
    )
    logging.info("Промпт для ИИ успешно получен")

    # Формируем объединенный текст из всех файлов
    logging.info("Начинаем объединение всех файлов в единый текст...")
    compound_text = ""
    total_paragraphs = 0

    for file in input_files:
        logging.info(f"Добавляем в объединенный текст файл: {file}")
        input_path = f"{inputs_dir}/{file}"

        try:
            # Читаем docx файл
            doc = docx.Document(input_path)
            text = ""

            # Формируем структурированный блок для файла
            text += "=" * 100 + "\n"
            text += f"<FILE_NAME> {file} </FILE_NAME>\n"
            text += "<FILE_CONTENT>\n"

            # Извлекаем параграфы
            paragraph_count = 0
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
                paragraph_count += 1

            text += "</FILE_CONTENT>\n"
            compound_text += text
            total_paragraphs += paragraph_count

            logging.info(
                f"Файл {file} добавлен: {paragraph_count} параграфов, {len(text)} символов"
            )

        except Exception as e:
            logging.error(f"Ошибка при чтении файла {file}: {str(e)}")
            raise

    logging.info(
        f"Объединенный текст готов: {total_paragraphs} параграфов, {len(compound_text)} символов"
    )

    # Отправляем объединенный текст на обработку ИИ
    logging.info("Отправка объединенного текста на обработку ИИ...")
    res = get_eval(
        compound_text, prompt, response_format=MultipleCharacteristicsWithFileName
    )

    # Обрабатываем результаты ИИ
    logging.info("Обработка результатов от ИИ...")
    characteristics_dict = {i.file_name: i for i in res.file_characteristics}
    generated_f_names = list(characteristics_dict.keys())

    logging.info(f"ИИ обработал {len(generated_f_names)} файлов")
    logging.debug(f"Обработанные файлы: {sorted(generated_f_names)}")
    logging.debug(f"Ожидаемые файлы: {sorted(input_files)}")

    # Проверяем, что все файлы были обработаны
    try:
        assert sorted(generated_f_names) == sorted(input_files)
        logging.info("✓ Все файлы успешно обработаны ИИ")
    except AssertionError:
        missing_files = set(input_files) - set(generated_f_names)
        extra_files = set(generated_f_names) - set(input_files)
        error_msg = f"Несоответствие файлов! Отсутствуют: {missing_files}, Лишние: {extra_files}"
        logging.error(error_msg)
        raise AssertionError(error_msg)

    # Сохраняем результаты в файл
    logging.info("Сохранение результатов в файл...")
    print_to_file(file_name, characteristics_dict)
    logging.info(f"Результаты успешно сохранены в: outputs/{file_name}")

    logging.info(
        f"=== РЕЖИМ 2 ЗАВЕРШЕН: Обработано {len(characteristics_dict)} файлов ==="
    )
    return characteristics_dict


def process_files_mode3(inputs_dir: str = "inputs_v2"):
    """
    Обрабатывает файлы в режиме 3 - двухэтапная обработка (гибридный подход).

    Режим 3: Комбинирует преимущества режимов 1 и 2:
    1. Сначала каждый файл обрабатывается индивидуально (режим 1)
    2. Затем результаты объединяются и рефинируются через пакетную обработку (режим 2)
    Это позволяет получить детальные характеристики и при этом обеспечить согласованность.

    Args:
        inputs_dir (str): Папка с входными docx файлами

    Returns:
        dict: Словарь с рафинированными характеристиками для каждого файла
    """
    logging.info("=== ЗАПУСК РЕЖИМА 3: Двухэтапная обработка (Гибридный подход) ===")
    logging.info(f"Папка входных данных: {inputs_dir}")

    # Получаем список входных файлов
    input_files = get_input_files(inputs_dir)
    logging.info(f"Найдено файлов для обработки: {len(input_files)}")

    # ЭТАП 1: Запускаем режим 1 для получения первичных характеристик
    logging.info("--- ЭТАП 1: Индивидуальная обработка файлов (Режим 1) ---")
    option1_results = process_files_mode1(inputs_dir=inputs_dir)
    logging.info(
        f"Этап 1 завершен: получены характеристики для {len(option1_results)} файлов"
    )

    # Генерируем имя выходного файла для режима 3
    output_file_name = f"{datetime.now().strftime('%Y-%m-%d__%H-%M-%S')}_Option3.txt"
    logging.info(f"Имя итогового выходного файла: {output_file_name}")

    # ЭТАП 2: Формируем объединенный текст из результатов этапа 1
    logging.info("--- ЭТАП 2: Объединение и рафинирование характеристик (Режим 2) ---")
    logging.info("Формируем объединенный текст из характеристик этапа 1...")

    compound_text = ""
    total_characteristics = 0

    for file_name_key, characteristics in sorted(option1_results.items()):
        logging.debug(f"Добавляем характеристики файла: {file_name_key}")

        # Формируем структурированный блок для файла
        compound_text += "=" * 100 + "\n"
        compound_text += f"<FILE_NAME> {file_name_key} </FILE_NAME>\n"
        compound_text += "<FILE_CONTENT>\n"

        # Добавляем характеристики в виде списка
        char_count = 0
        for char in characteristics.characteristics:
            compound_text += f"- {char.characteristic}\n"
            char_count += 1

        compound_text += "</FILE_CONTENT>\n"
        total_characteristics += char_count

        logging.info(f"Файл {file_name_key}: добавлено {char_count} характеристик")

    logging.info(
        f"Объединенный текст готов: {total_characteristics} характеристик из {len(option1_results)} файлов"
    )

    # Отправляем объединенные характеристики на рафинирование через ИИ
    logging.info("Отправка характеристик на рафинирование через ИИ...")
    res = get_eval(
        compound_text,
        get_prompt(2),  # Используем промпт из режима 2 для объединенной обработки
        response_format=MultipleCharacteristicsWithFileName,
    )

    # Обрабатываем рафинированные результаты
    logging.info("Обработка рафинированных результатов...")
    characteristics_dict = {i.file_name: i for i in res.file_characteristics}
    generated_f_names = list(characteristics_dict.keys())

    logging.info(f"ИИ рафинировал характеристики для {len(generated_f_names)} файлов")
    logging.debug(f"Рафинированные файлы: {sorted(generated_f_names)}")

    # Проверяем, что все файлы были обработаны
    original_files = list(option1_results.keys())
    try:
        assert sorted(generated_f_names) == sorted(original_files)
        logging.info("✓ Все файлы успешно рафинированы")
    except AssertionError:
        missing_files = set(original_files) - set(generated_f_names)
        extra_files = set(generated_f_names) - set(original_files)
        error_msg = f"Несоответствие файлов при рафинировании! Отсутствуют: {missing_files}, Лишние: {extra_files}"
        logging.error(error_msg)
        raise AssertionError(error_msg)

    # Сохраняем итоговые результаты
    logging.info("Сохранение итоговых рафинированных результатов...")
    print_to_file(output_file_name, characteristics_dict)
    logging.info(f"Итоговые результаты сохранены в: outputs/{output_file_name}")

    logging.info(
        f"=== РЕЖИМ 3 ЗАВЕРШЕН: Двухэтапная обработка {len(characteristics_dict)} файлов успешно завершена ==="
    )
    return characteristics_dict
