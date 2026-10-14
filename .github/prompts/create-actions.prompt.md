---
name: create-actions
description: Налаштовує матричний CI через github-actions
agent: build-engineer
---

# create-actions

Передумови: Успішний create-build; scripts/ci.py існує.

Дії: Прочитай і застосуй skill github-actions. Workflow запускає лише scripts/ci.py для збірки і тестів.

Skill: [.github/skills/github-actions/SKILL.md](../skills/github-actions/SKILL.md).

Виконай `python scripts/agent.py create-actions` із кореня репозиторію.

Очікуваний результат: .github/workflows/ci.yml.
Перевірка: python scripts/agent.py check.
Помилка: Неправильна матриця ОС, відсутній скрипт CI або конфлікт workflow.
Після помилки зупинись, покажи stderr та exit code. Повторний запуск не
переписує файли користувача й не дублює конфігурацію. Не роби commit/push.

