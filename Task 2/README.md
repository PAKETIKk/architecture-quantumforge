# Формирование базы знаний

Перейти в папку Task 2

```powershell
cd "Task 2"
```

Скачать полные статьи

```powershell
python download_full_pages.py
```

Подготовить очищенные документы

```powershell
python prepare_task2_documents.py
```

Заменить термины по `terms_map.json`. Формат словаря: исходный термин — вымышленная замена.

```powershell
python apply_terms_map.py
```

После валидации переименовать `task2_documents/` в `knowledge_base/`:

```powershell
Rename-Item task2_documents knowledge_base
```