# iFlow Workflow Runner

**Гарантированное выполнение AI-задач в заданном порядке.**

## Быстрый старт

```bash
# Интерактивный режим - выбираешь workflow, вводишь параметры
python runner.py

# Или с параметрами
python runner.py demo -i user_name=Test -i topic="My topic"
```

## Интерактивный режим

Запусти без аргументов:

```
$ python runner.py

============================================================
iFlow Workflow Runner
============================================================

Configuration:
  PROJECT_ROOT:   /var/www/my-project
  WORKFLOWS_DIR:  /var/www/my-project/.iflow/workflows
  ...

============================================================
Available Workflows
============================================================

  [1] code-review — Code Review
      Анализирует изменения в коде и создаёт рекомендации...

  [2] demo
      Demo Workflow
      Демонстрация работы workflow с передачей контекста...

  [3] drupal-sdc — Drupal SDC Component Builder
      Создаёт SDC компоненты Drupal...

Select workflow (number or name): 3

============================================================
Workflow Inputs
============================================================

  component_name: Имя компонента в snake_case
      Example: hero_banner
    > component_name: hero_banner

  requirements: Описание требований к компоненту
      Example: Баннер с заголовком, CTA кнопкой...
    > requirements: Баннер с заголовком и кнопкой

  module: Машинное имя модуля Drupal
      Default: custom
      (optional)
    > module: my_module

============================================================
Ready to Execute
============================================================

  Workflow: Drupal SDC Component Builder
  Steps: 7

  Inputs:
    component_name: hero_banner
    requirements: Баннер с заголовком и кнопкой
    module: my_module

Proceed? [Y/n]: y
```

## Использование в любом проекте

```bash
# Структура в твоём проекте
my-project/
├── .iflow/
│   ├── .env              # Конфигурация (опционально)
│   ├── workflows/        # Твои workflow
│   │   ├── my-task.yaml
│   │   └── code-review.yaml
│   └── prompts/          # Твои промпты
│       └── conventions.md
└── src/

# Запуск из корня проекта
python /path/to/runner.py
```

## Формат workflow с inputs

```yaml
name: "My Workflow"
description: "Описание для списка workflow"

# Входные параметры (запрашиваются интерактивно)
inputs:
  param_name:
    description: "Описание параметра"
    required: true           # Обязательный (по умолчанию true)
    example: "пример ввода"  # Показывается как подсказка
    default: "value"         # Значение по умолчанию

  optional_param:
    description: "Опциональный параметр"
    required: false
    default: "default_value"

# Шаги
steps:
  - name: step_1
    prompt: "Параметр: ${{ inputs.param_name }}"
```

## Переменные окружения

| Переменная | Описание | По умолчанию |
|------------|----------|--------------|
| `IFLOW_PROJECT_ROOT` | Корневая директория проекта | `cwd` |
| `IFLOW_WORKFLOWS_DIR` | Директория с workflow | `.iflow/workflows` |
| `IFLOW_PROMPTS_DIR` | Директория с промптами | `.iflow/prompts` |

## Команды

```bash
# Интерактивный режим
python runner.py

# Показать конфигурацию
python runner.py --info

# Запустить workflow (без подтверждения)
python runner.py demo -i name=test -y

# С подробным выводом
python runner.py demo --verbose

# Только валидация
python runner.py demo --dry-run

# Из другой директории
python runner.py -C /path/to/project
```

## Alias для удобства

```bash
# ~/.bashrc или ~/.zshrc
alias iflow-run='/path/to/venv/bin/python /path/to/runner.py'

# Использование
cd /var/www/drupal
iflow-run
```

## Структура файлов

```
workflow-runner/
├── runner.py              # Основной скрипт
├── .env.example           # Пример конфигурации
├── requirements.txt       # Зависимости
├── workflows/             # Встроенные workflow
│   ├── demo.yaml          # Демонстрация
│   ├── drupal-sdc.yaml    # Drupal SDC компоненты
│   └── code-review.yaml   # Code review
└── prompts/               # Промпты
```
