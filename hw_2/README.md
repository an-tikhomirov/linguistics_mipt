# ДЗ 2 — Морфоразбор, WSD

Установить зависимости: pip install -r requirements.txt.
Запуск сбора и анализа: python pipeline.py (перезапишет morph.csv, review.csv, metadata.json; сохраните текущие файлы, если нужно).
Повтор ручного аудита предоставленного вывода: python audit.py.
Файл dataset_reconstructed.csv восстановлен из позиций токенов; dataset.csv создаётся pipeline.py.
review_annotated.csv содержит ручной эталон, причины исключений и результаты сравнения. 27 неоднозначных или повреждённых токенов исключены из метрик.
