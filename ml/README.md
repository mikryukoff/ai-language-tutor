###  Настройка окружения

Создайте файл `.env` в корневой директории проекта:

Отредактируйте файл `.env` и укажите следующие переменные:

```env
# Hugging Face API токен
# Получить можно здесь: https://huggingface.co/settings/tokens
HF_API_TOKEN=your_huggingface_token_here

# Путь к бинарнику whisper-cli (нужно указывать полный путь)
# По умолчанию (после сборки):
WHISPER_BIN=ml/whisper.cpp/build/bin/whisper-cli

# Путь к модели для whisper.cpp (нужно указывать полный путь)
# Доступные модели: tiny, base, small, medium, large
# .en модели оптимизированы для английского языка
MODEL=ml/whisper.cpp/models/ggml-small.en.bin
```