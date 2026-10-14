---
name: create-project
description: Створює Hello World через project-scaffold
agent: build-engineer
---

# create-project

Передумови: Успішний git-init; README.md і .gitignore.

Дії: Прочитай і застосуй skill project-scaffold. Створи файли лише з його assets.

Skill: [.github/skills/project-scaffold/SKILL.md](../skills/project-scaffold/SKILL.md).

Виконай `python scripts/agent.py create-project` із кореня репозиторію.

Очікуваний результат: src/main.cpp, src/add.cpp, include/add.hpp, docs/project.md.
Перевірка: Перевір існування кожного файла та інструкцію запуску в docs/project.md..
Помилка: Відсутній skill або конфлікт із наявним вихідним файлом.
Після помилки зупинись, покажи stderr та exit code. Повторний запуск не
переписує файли користувача й не дублює конфігурацію. Не роби commit/push.

