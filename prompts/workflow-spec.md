# iFlow Workflow Specification

> Полная спецификация формата workflow для iFlow CLI Runner.

## Обзор

Workflow — это YAML-файл, описывающий последовательность шагов, которые выполняет AI-агент. Каждый шаг содержит промпт и может зависеть от результатов предыдущих шагов.

**Ключевые принципы:**
- Гарантированный порядок выполнения
- Передача контекста между шагами
- Поддержка переменных и подстановок
- Интеграция с инструментами iFlow CLI

---

## Структура workflow

```yaml
# Метаданные
name: "Workflow Name"
description: "Краткое описание (показывается в списке workflow)"

# Глобальные настройки
timeout: 600              # Таймаут в секундах (default: 600)
approval_mode: YOLO       # DEFAULT | AUTO_EDIT | YOLO | PLAN

# Переменные окружения
env:
  VAR_NAME: value

# Входные параметры
inputs:
  param_name:
    description: "Описание"
    required: true
    default: "value"
    example: "пример"

# Шаги
steps:
  - name: step_name
    prompt: |
      Текст промпта с ${{ variables }}
    depends_on:
      - previous_step
```

---

## Секция `name` и `description`

```yaml
name: "Drupal SDC Component Builder"
description: "Создаёт SDC компоненты Drupal по регламентированному процессу"
```

- `name` — отображается при запуске и в списке workflow
- `description` — краткое описание, показывается в интерактивном режиме

---

## Секция `env`

Глобальные переменные, доступные во всех шагах через `${{ env.VAR_NAME }}`.

```yaml
env:
  PROJECT_ROOT: /var/www/drupal
  DRUPAL_VERSION: "10"
  AUTHOR: Developer
```

**Предопределённые переменные:**
- `PROJECT_ROOT` — корневая директория проекта
- `WORKFLOWS_DIR` — директория с workflow файлами
- `PROMPTS_DIR` — директория с промптами

---

## Секция `inputs`

Параметры, которые пользователь указывает при запуске workflow.

```yaml
inputs:
  component_name:
    description: "Имя компонента в snake_case"
    required: true
    example: "hero_banner"
  
  module:
    description: "Машинное имя модуля Drupal"
    required: false
    default: "custom"
    example: "my_module"
  
  requirements:
    description: "Требования к компоненту"
    required: true
```

**Поля input:**
| Поле | Тип | Обязательное | Описание |
|------|-----|--------------|----------|
| `description` | string | да | Описание параметра |
| `required` | boolean | нет (default: true) | Обязательный ли параметр |
| `default` | string | нет | Значение по умолчанию |
| `example` | string | нет | Пример для подсказки |

---

## Секция `steps`

Массив шагов, выполняемых последовательно.

```yaml
steps:
  - name: analyze
    description: "Анализирует требования"
    prompt: |
      Проанализируй: ${{ inputs.requirements }}
    output_format: json
    
  - name: implement
    description: "Реализует код"
    prompt: |
      Реализуй на основе анализа:
      ${{ steps.analyze }}
    depends_on:
      - analyze
```

### Поля шага

| Поле | Тип | Обязательное | Описание |
|------|-----|--------------|----------|
| `name` | string | **да** | Идентификатор шага (для ссылок) |
| `description` | string | нет | Описание шага |
| `prompt` | string | да* | Текст промпта |
| `prompt_file` | string | да* | Путь к файлу с промптом |
| `depends_on` | array | нет | Список зависимостей |
| `context` | array | нет | Переменные для контекста |
| `output_format` | string | нет | `text` или `json` |
| `interactive` | boolean | нет | Запросить подтверждение перед выполнением |
| `approval` | string | нет | Режим подтверждения: `ask`, `auto`, `yolo`, `plan` |
| `on_failure` | object | нет | Обработка ошибок |

*Одно из: `prompt` или `prompt_file`

### `prompt` vs `prompt_file`

**Встроенный промпт:**
```yaml
prompt: |
  Проанализируй задачу: ${{ inputs.task }}
```

**Промпт из файла:**
```yaml
prompt_file: prompts/analyze.md
```

Файлы ищутся в порядке:
1. Рядом с workflow файлом
2. В `PROMPTS_DIR`
3. В `RUNNER_DIR/prompts`

---

## Переменные и подстановки

### Форматы

```yaml
# Полный формат (рекомендуется)
${{ inputs.param_name }}
${{ env.VAR_NAME }}
${{ steps.step_name }}
${{ steps.step_name.outputs.field }}

# Короткий формат (для простых случаев)
${param_name}
${PROJECT_ROOT}
```

### Доступные переменные

| Переменная | Описание |
|------------|----------|
| `${{ inputs.KEY }}` | Входной параметр |
| `${{ env.KEY }}` | Переменная окружения |
| `${{ steps.NAME }}` | Результат выполнения шага |
| `${{ steps.NAME.outputs.FIELD }}` | Поле из JSON-результата |
| `${{ config.KEY }}` | Конфигурация (PROJECT_ROOT, и т.д.) |

### Примеры использования

```yaml
steps:
  - name: analyze
    prompt: |
      Компонент: ${{ inputs.component_name }}
      Проект: ${{ env.PROJECT_ROOT }}
    output_format: json
    
  - name: implement
    prompt: |
      Используй анализ:
      ${{ steps.analyze }}
      
      Конкретное поле: ${{ steps.analyze.outputs.props }}
    depends_on:
      - analyze
```

---

## Режимы `approval_mode`

| Режим | Описание | Использование |
|-------|----------|---------------|
| `DEFAULT` | Запрос на каждое действие | **По умолчанию** — безопасный режим |
| `AUTO_EDIT` | Авто-редактирование | Для кодогенерации |
| `YOLO` | Полный авто-режим | Для доверенных workflow |
| `PLAN` | Только чтение, без изменений | Для анализа, code review |

```yaml
# Глобальный режим (default: DEFAULT)
approval_mode: DEFAULT

steps:
  - name: safe_operation
    # Наследует глобальный режим
    
  - name: dangerous_operation
    approval: ask      # Запрашивать подтверждение (DEFAULT)
    
  - name: code_generation  
    approval: auto     # Авто-редактирование (AUTO_EDIT)
    
  - name: trusted_task
    approval: yolo     # Полный авто (YOLO)
```

**Значения `approval` для шага:**
| Значение | Эквивалент | Описание |
|----------|------------|----------|
| `ask` | DEFAULT | Запрашивать подтверждение |
| `auto` | AUTO_EDIT | Авто-редактирование |
| `yolo` | YOLO | Полный авто-режим |
| `plan` | PLAN | Только чтение |

---

## Инструменты iFlow CLI

AI-агент имеет доступ к следующим инструментам:

### Файловые операции

| Инструмент | Описание |
|------------|----------|
| `read_file` | Чтение файла (текст, PDF, DOCX, Excel, изображения) |
| `write_file` | Создание/перезапись файла |
| `replace` | Точная замена текста в файле |
| `glob` | Поиск файлов по паттерну (`**/*.ts`) |
| `search_file_content` | Поиск по содержимому (regex) |
| `list_directory` | Листинг директории |
| `xml_escape` | Экранирование XML/HTML |

### Выполнение команд

| Инструмент | Описание |
|------------|----------|
| `run_shell_command` | Выполнение shell команды |
| `ReadCommandOutput` | Чтение вывода фоновой команды |

### Web

| Инструмент | Описание |
|------------|----------|
| `web_search` | Веб-поиск |
| `web_fetch` | Загрузка и обработка URL |

### AI и агенты

| Инструмент | Описание |
|------------|----------|
| `task` | Запуск субагента |
| `image_read` | Анализ изображений (VL model) |
| `Skill` | Вызов специализированного skill |

### Управление

| Инструмент | Описание |
|------------|----------|
| `todo_write` | Создание списка задач |
| `todo_read` | Чтение списка задач |
| `ask_user_question` | Вопрос пользователю |
| `save_memory` | Сохранение в долгосрочную память |

### Специализированные агенты (через `task`)

```yaml
task:
  subagent_type: "general-purpose"   # Общие задачи
  subagent_type: "plan-agent"        # Планирование
  subagent_type: "explore-agent"     # Исследование кодовой базы
  subagent_type: "frontend-tester"   # Тестирование UI
  subagent_type: "ai-engineer"       # LLM-приложения
```

---

## Обработка ошибок

```yaml
steps:
  - name: validate
    description: "Проверяет код"
    prompt: "Проверь код"
    depends_on:
      - implement
    
    on_failure:
      retry: 2       # Повторные попытки (реальный retry)
      notify: true   # Вывести уведомление при ошибке
```

**Поля `on_failure`:**
| Поле | Тип | Описание |
|------|-----|----------|
| `retry` | number | Количество повторных попыток при ошибке |
| `notify` | boolean | Вывести уведомление при ошибке |

При `retry: 2` шаг будет выполнен до 3 раз (1 основной + 2 повтора).

---

## Примеры workflow

### Минимальный workflow

```yaml
name: "Simple Task"
description: "Простой одношаговый workflow"

inputs:
  task:
    description: "Что сделать"

steps:
  - name: execute
    prompt: "Выполни: ${{ inputs.task }}"
```

### Workflow с анализом и генерацией

```yaml
name: "Feature Builder"
description: "Анализирует требования и создаёт код"

inputs:
  feature_name:
    description: "Название фичи"
    required: true
  
  requirements:
    description: "Требования"
    required: true

env:
  PROJECT_ROOT: /var/www/project

timeout: 900
approval_mode: YOLO

steps:
  - name: analyze
    description: "Анализ требований"
    prompt: |
      Проанализируй требования к фиче "${{ inputs.feature_name }}":
      ${{ inputs.requirements }}
      
      Определи:
      1. Какие файлы создать
      2. Структуру кода
      3. Зависимости
    output_format: json
    
  - name: scaffold
    description: "Создание структуры"
    prompt: |
      Создай файлы по анализу:
      ${{ steps.analyze }}
      
      В директории: ${{ env.PROJECT_ROOT }}
    depends_on:
      - analyze
    
  - name: implement
    description: "Реализация"
    prompt: |
      Реализуй код для: ${{ inputs.feature_name }}
      
      Анализ: ${{ steps.analyze }}
    depends_on:
      - scaffold
    
  - name: test
    description: "Тесты"
    prompt: "Создай тесты для реализованного кода"
    depends_on:
      - implement
    
  - name: summary
    description: "Отчёт"
    prompt: |
      Создай итоговый отчёт о фиче ${{ inputs.feature_name }}.
      Включи список созданных файлов и инструкции.
    depends_on:
      - test
```

### Code Review workflow

```yaml
name: "Code Review"
description: "Анализирует изменения в коде"
approval_mode: PLAN  # Только чтение

inputs:
  branch:
    description: "Ветка для анализа"
    required: true

steps:
  - name: diff
    prompt: |
      Получи diff ветки ${{ inputs.branch }}:
      git diff main...${{ inputs.branch }}
    
  - name: security
    prompt: |
      Проверь на security issues:
      ${{ steps.diff }}
    depends_on:
      - diff
    
  - name: quality
    prompt: |
      Проверь качество кода:
      ${{ steps.diff }}
    depends_on:
      - diff
    
  - name: report
    prompt: |
      Сформируй отчёт code review.
      Security: ${{ steps.security }}
      Quality: ${{ steps.quality }}
    depends_on:
      - security
      - quality
```

---

## Best Practices

### 1. Именование

```yaml
# Хорошо
steps:
  - name: analyze_requirements
  - name: create_structure
  - name: implement_code

# Плохо
steps:
  - name: step1
  - name: step2
```

### 2. Явные зависимости

```yaml
# Хорошо — явные зависимости
steps:
  - name: analyze
  - name: implement
    depends_on: [analyze]
  - name: test
    depends_on: [implement]

# Плохо — неявный порядок (работает, но неочевидно)
steps:
  - name: analyze
  - name: implement
  - name: test
```

### 3. Контекст через переменные

```yaml
# Хорошо — структурированный контекст
- name: implement
  prompt: |
    Реализуй на основе:
    
    ## Анализ
    ${{ steps.analyze }}
    
    ## Требования
    ${{ inputs.requirements }}
  context:
    - analyze

# Плохо — дублирование
- name: implement
  prompt: "${{ steps.analyze }} ${{ steps.analyze }}"
```

### 4. Выбор approval_mode

```yaml
# Только чтение → PLAN
approval_mode: PLAN

# Генерация кода → YOLO или AUTO_EDIT
approval_mode: YOLO

# Опасные операции → DEFAULT
approval_mode: DEFAULT
```

### 5. Таймауты

```yaml
# Быстрые задачи
timeout: 120

# Генерация кода
timeout: 600

# Сложные многошаговые процессы
timeout: 1200
```

---

## Интеграция с проектом

### Структура

```
my-project/
├── .iflow/
│   ├── .env                    # Конфигурация
│   ├── workflows/              # Workflow файлы
│   │   ├── feature.yaml
│   │   └── review.yaml
│   └── prompts/                # Промпт-файлы
│       ├── conventions.md
│       └── templates.md
└── src/
```

### .env файл

```bash
# .iflow/.env
IFLOW_PROJECT_ROOT=/var/www/my-project
IFLOW_WORKFLOWS_DIR=.iflow/workflows
IFLOW_PROMPTS_DIR=.iflow/prompts
```

---

## Отладка

```bash
# Показать конфигурацию
python runner.py --info

# Валидация без запуска
python runner.py workflow.yaml --dry-run

# Подробный вывод
python runner.py workflow.yaml --verbose

# Debug: thinking, tools, subagents
python runner.py workflow.yaml --debug
```

---

## Краткий справочник

```yaml
# Структура
name: string
description: string
timeout: number                    # default: 600
approval_mode: DEFAULT|AUTO_EDIT|YOLO|PLAN  # default: DEFAULT
env: { VAR: value }
inputs: { name: { description, required, default, example } }
steps: [{ name, prompt|prompt_file, depends_on, output_format, interactive, approval, on_failure }]

# Переменные
${{ inputs.KEY }}       # Входной параметр
${{ env.KEY }}          # Переменная окружения
${{ steps.NAME }}       # Результат шага
${VAR}                  # Короткий формат

# Шаг
- name: identifier
  prompt: text
  prompt_file: path.md
  depends_on: [step1, step2]
  context: [step1]
  output_format: text | json
  interactive: boolean           # Запросить подтверждение перед шагом
  approval: ask|auto|yolo|plan   # Переопределить режим подтверждения
  on_failure:
    retry: n                     # Количество повторных попыток
    notify: boolean              # Уведомление при ошибке
```
