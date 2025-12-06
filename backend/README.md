# 🎓 AIEnglishTutor - Документация API

**Версия API:** 1.0  
**Версия OpenAPI:** 3.1.0

---

## 🔐 Аутентификация
API использует аутентификацию по токену OAuth2 Password Bearer для защищенных конечных точек.

### Процесс аутентификации:
1. Зарегистрируйте нового пользователя по адресу `/api/v1/users/registration`
2. Аутентифицируйтесь по адресу `/api/v1/users/authorization` для получения токена доступа
3. Включайте токен в последующие запросы:  
   `Authorization: Bearer <access_token>`

---

## 📋 Конечные точки API

### 👤 Управление пользователями

#### Регистрация нового пользователя
```http
POST /api/v1/users/registration
```
Создает новую учетную запись пользователя и возвращает токен доступа.
Логин должен быть уникальным, а пароль содержать как минимум одну цифру и символ в верхнем регистре.

**Тело запроса:**
```json
{
  "login": "student123",
  "grade": 10,
  "password": "secuRepassword123"
}
```

**Ответ (201):**
```json
{
  "user": {
    "login": "student123",
    "grade": 10,
    "hashed_password": "hashed_value"
  },
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer"
}
```

#### Аутентификация пользователя
```http
POST /api/v1/users/authorization
```
Аутентифицирует пользователя по логину и паролю.

**Тело запроса:**
```json
{
  "login": "student123",
  "password": "secuRepassword123"
}
```

**Ответ (200):** Такой же, как при регистрации.

### 📝 Управление попытками

#### Начать новую попытку
```http
POST /api/v1/attempts/start
```
Начинает новую попытку со случайными упражнениями на чтение и эссе.

**Безопасность:** Требуется аутентификация

**Ответ (200):**
```json
{
    "attempt_num": 4,
    "user_id": 1,
    "reading_exercise_id": 1,
    "essay_exercise_id": 4,
    "completed_at": null,
    "reading_exercise": {
        "content": "Climate change is one of the most pressing issues...",
        "questions": {
            "1": "What is climate change primarily caused by?",
            "2": "How much has the Earth's temperature risen since the 19th century?",
            "3": "What are some consequences of global warming mentioned in the text?"
        }
    },
    "essay_exercise": {
        "essay_theme": "The Role of Technology in Education",
        "essay_rules": "Write 200-250 words discussing how technology has transformed education. Consider both advantages and potential drawbacks of digital learning tools."
    }
}
```

#### Завершить попытку
```http
GET /api/v1/attempts/end
```
Завершает попытку с упражнениями на чтение и эссе.

**Безопасность:** Требуется аутентификация

**Параметры запроса:**
- `attempt_num` (обязательно): Номер попытки

**Ответ (200):**
```json
{
  "attempt_num": 5,
  "user_id": 123,
  "reading_exercise_id": 45,
  "essay_exercise_id": 67,
  "completed_at": "2024-01-15T10:30:00Z"
}
```

#### Получить детали попытки
```http
GET /api/v1/attempts/{attempt_num}
```
Получает детали попытки с упражнениями.

**Безопасность:** Требуется аутентификация

**Параметры пути:**
- `attempt_num` (обязательно): Номер попытки

**Ответ (200):** Такой же, как при начале попытки.

---

# 📚 Управление упражнениями (Английский контент, русская обратная связь)

#### Создать одно упражнение на чтение
```http
POST /api/v1/exercises/reading/single
```
Создает одно упражнение на понимание прочитанного.

**Тело запроса (на английском):**
```json
{
  "content": "Global warming is one of the most pressing issues facing humanity today. The rise in average global temperatures has led to melting ice caps, rising sea levels, and more frequent extreme weather events. Scientists warn that without immediate action, the consequences could be catastrophic.",
  "questions": {
    "1": "What is one of the most pressing issues mentioned in the text?",
    "2": "What are three consequences of rising global temperatures?",
    "3": "What do scientists warn about?"
  }
}
```

#### Создать несколько упражнений на чтение
```http
POST /api/v1/exercises/reading/batch
```
Создает несколько упражнений на чтение за один раз.

**Тело запроса (на английском):**
```json
[
  {
    "content": "The Industrial Revolution marked a major turning point in history. Beginning in Britain in the late 18th century, it transformed societies from agrarian to industrial economies, leading to urbanization and significant technological advancements.",
    "questions": {
      "1": "Where and when did the Industrial Revolution begin?",
      "2": "What type of economies did it transform societies from?",
      "3": "What were two major consequences mentioned?"
    }
  },
  {
    "content": "Photosynthesis is the process by which plants convert light energy into chemical energy. Using chlorophyll, plants absorb sunlight and combine carbon dioxide with water to produce glucose and oxygen. This process is fundamental to life on Earth.",
    "questions": {
      "1": "What is the definition of photosynthesis?",
      "2": "What pigment do plants use to absorb sunlight?",
      "3": "What are the two main products of photosynthesis?"
    }
  }
]
```

#### Создать одно упражнение на эссе
```http
POST /api/v1/exercises/essay/single
```
Создает одно упражнение на написание эссе.

**Тело запроса (на английском):**
```json
{
  "essay_theme": "The impact of social media on modern communication",
  "essay_rules": "Write a 300-350 word essay discussing both positive and negative effects of social media on interpersonal communication. Include at least three arguments for each side and provide a balanced conclusion."
}
```

#### Создать несколько упражнений на эссе
```http
POST /api/v1/exercises/essay/batch
```
Создает несколько упражнений на эссе за один раз.

**Тело запроса (на английском):**
```json
[
  {
    "essay_theme": "Climate change mitigation strategies",
    "essay_rules": "Describe three effective strategies for mitigating climate change. For each strategy, explain how it works and why it's important. Aim for 250-300 words."
  },
  {
    "essay_theme": "The role of artificial intelligence in education",
    "essay_rules": "Discuss how AI technologies are transforming education. Cover at least three applications of AI in learning environments and analyze their potential benefits and drawbacks. Write 300-350 words."
  }
]
```

---

### 📊 Оценка упражнений

#### Проверить ответы на чтение
```http
POST /api/v1/exercises/reading/result
```
Проверяет ответы на упражнение по пониманию прочитанного.

**Безопасность:** Требуется аутентификация

**Параметры запроса:**
- `attempt_num` (обязательно): Номер попытки

**Тело запроса (ответы пользователя - на английском):**
```json
[
  {
    "question": "What is one of the most pressing issues mentioned in the text?",
    "user_answer": "Global warming is the most pressing issue."
  },
  {
    "question": "What are three consequences of rising global temperatures?",
    "user_answer": "Melting ice caps, rising sea levels, and extreme weather."
  },
  {
    "question": "What do scientists warn about?",
    "user_answer": "They warn about catastrophic consequences without action."
  }
]
```

**Ответ (200):** *Обратная связь на русском*
```json
{
  "attempt_id": 5,
  "answers_result": [
    {
      "question": "What is one of the most pressing issues mentioned in the text?",
      "user_answer": "Global warming is the most pressing issue.",
      "is_correct": true,
      "ai_feedback": "Верно! Вы точно определили главную проблему, упомянутую в тексте."
    },
    {
      "question": "What are three consequences of rising global temperatures?",
      "user_answer": "Melting ice caps, rising sea levels, and extreme weather.",
      "is_correct": true,
      "ai_feedback": "Отличный ответ! Вы правильно перечислили все три последствия, упомянутые в тексте."
    },
    {
      "question": "What do scientists warn about?",
      "user_answer": "They warn about catastrophic consequences without action.",
      "is_correct": true,
      "ai_feedback": "Правильно! Вы верно передали предупреждение ученых о необходимости срочных действий."
    }
  ]
}
```

#### Проверить эссе
```http
POST /api/v1/exercises/essay/result
```
Проверяет эссе на ошибки и предоставляет обратную связь.

**Безопасность:** Требуется аутентификация

**Параметры запроса:**
- `user_essay` (обязательно): Текст эссе для проверки (на английском)
- `attempt_num` (обязательно): Номер попытки

**Пример запроса:**
```
POST /api/v1/exercises/essay/result?attempt_num=5&user_essay=Social%20media%20has%20revolutionized%20how%20we%20communicate.%20On%20positive%20side%2C%20it%20connect%20people%20across%20the%20world%20instantly.%20We%20can%20share%20news%2C%20photos%2C%20and%20stay%20in%20touch%20with%20friends%20and%20family.%20However%2C%20social%20media%20also%20have%20negative%20effects.%20People%20spend%20too%20much%20time%20on%20screens%20and%20less%20time%20in%20real%20life%20interactions.%20Also%2C%20misinformation%20spread%20quickly%20on%20these%20platforms.%20In%20conclusion%2C%20while%20social%20media%20offer%20many%20benefits%2C%20we%20must%20use%20it%20responsibly.
```

**Ответ (200):** *Обратная связь на русском*
```json
{
  "essay_theme": "The impact of social media on modern communication",
  "essay_rules": "Write a 300-350 word essay discussing both positive and negative effects of social media on interpersonal communication. Include at least three arguments for each side and provide a balanced conclusion.",
  "attempt_id": 5,
  "user_essay": "Social media has revolutionized how we communicate. On positive side, it connect people across the world instantly. We can share news, photos, and stay in touch with friends and family. However, social media also have negative effects. People spend too much time on screens and less time in real life interactions. Also, misinformation spread quickly on these platforms. In conclusion, while social media offer many benefits, we must use it responsibly.",
  "essay_result": [
    {
      "error_fragment": "On positive side",
      "error_type": "article_omission",
      "explanation": "Пропущен определенный артикль 'the' перед 'positive side'",
      "correction": "On the positive side"
    },
    {
      "error_fragment": "it connect people",
      "error_type": "subject_verb_agreement",
      "explanation": "Неправильное согласование подлежащего и сказуемого в третьем лице единственного числа",
      "correction": "it connects people"
    },
    {
      "error_fragment": "social media also have negative effects",
      "error_type": "subject_verb_agreement",
      "explanation": "'Social media' часто используется как существительное в единственном числе, требуется 'has'",
      "correction": "social media also has negative effects"
    },
    {
      "error_fragment": "misinformation spread quickly",
      "error_type": "subject_verb_agreement",
      "explanation": "Неправильное согласование подлежащего и сказуемого в настоящем времени",
      "correction": "misinformation spreads quickly"
    },
    {
      "error_fragment": "social media offer many benefits",
      "error_type": "subject_verb_agreement",
      "explanation": "Требуется форма третьего лица единственного числа для 'social media'",
      "correction": "social media offers many benefits"
    }
  ]
}
```

---

### 🩺 Проверка работоспособности
```http
GET /health
```
Простая конечная точка для проверки работы API.

**Ответ (200):**
```json
{}
```

---

## ⚠️ Обработка ошибок

Все ответы об ошибках следуют единому формату:

```json
{
  "type": "ValidationError",
  "message": "Неверные входные данные",
  "status_code": 422,
  "request_id": "f949f1b1-76cd-4ce8-8cba-982f506378b4",
  "timestamp": "2024-01-15T10:30:00Z",
  "details": { /* опциональные дополнительные детали */ }
}
```

### Распространенные HTTP-статусы:
- **200**: Успешный запрос
- **201**: Ресурс успешно создан
- **401**: Требуется аутентификация
- **403**: Недостаточно прав
- **404**: Ресурс не найден
- **409**: Конфликт ресурсов (например, дубликат пользователя)
- **422**: Ошибка валидации в данных запроса
- **500**: Внутренняя ошибка сервера

---

## 📦 Модели данных

### UserCreate
```json
{
  "login": "string (5-20 символов)",
  "grade": "integer",
  "password": "string (8-50 символов)"
}
```

### UserAuth
```json
{
  "login": "string (5-20 символов)",
  "password": "string (8-50 символов)"
}
```

### ReadingSchema
```json
{
  "content": "string",
  "questions": {
    "question_key": "question_text"
  }
}
```

### EssaySchema
```json
{
  "essay_theme": "string",
  "essay_rules": "string"
}
```

### AttemptWithExercisesSchema
```json
{
  "attempt_num": "integer",
  "user_id": "integer",
  "reading_exercise_id": "integer",
  "essay_exercise_id": "integer",
  "completed_at": "datetime или null",
  "reading_exercise": { /* ReadingSchema */ },
  "essay_exercise": { /* EssaySchema */ }
}
```

---

## 🚀 Быстрый старт

1. **Зарегистрируйте нового пользователя:**
```bash
curl -X POST "https://api.aienglishtutor.com/api/v1/users/registration" \
  -H "Content-Type: application/json" \
  -d '{"login":"testuser","grade":10,"password":"testpass123"}'
```

2. **Аутентифицируйтесь:**
```bash
curl -X POST "https://api.aienglishtutor.com/api/v1/users/authorization" \
  -H "Content-Type: application/json" \
  -d '{"login":"testuser","password":"testpass123"}'
```

3. **Начните новую попытку:**
```bash
curl -X POST "https://api.aienglishtutor.com/api/v1/attempts/start" \
  -H "Authorization: Bearer ВАШ_ТОКЕН_ЗДЕСЬ"
```

---

## 📝 Примечания
- Все даты возвращаются в формате ISO 8601
- Пароли должны быть от 8 до 50 символов
- Имена пользователей должны быть от 5 до 20 символов
- Пакетные операции поддерживают до 100 элементов за запрос
- API ограничивает частоту запросов до 100 запросов в минуту на пользователя

---