---
name: git-init
description: Перевіряє Git і доповнює .gitignore
agent: build-engineer
---

# git-init

Передумови: README.md; Python 3.10+; Git; робота всередині окремого каталогу проєкту.

Дії: Створи Git-репозиторій, якщо його немає. Доповни .gitignore, зберігаючи наявні правила, і покажи git status.

Виконай `python scripts/agent.py git-init` із кореня репозиторію.

Очікуваний результат: .gitignore, Git-репозиторій.
Перевірка: git status --short; git check-ignore build/CMakeCache.txt.
Помилка: Git недоступний або корінь репозиторію не збігається з каталогом проєкту.
Після помилки зупинись, покажи stderr та exit code. Повторний запуск не
переписує файли користувача й не дублює конфігурацію. Не роби commit/push.

