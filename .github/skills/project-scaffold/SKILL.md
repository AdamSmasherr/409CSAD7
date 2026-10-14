---
name: project-scaffold
description: Створює C++17 Hello World і структуру проєкту 409CSAD7 для лабораторної 1
---

# Створення проєкту

Застосовуй під час create-project. Вхід: language=C++, project=409CSAD7,
variant=1; корінь поточного Git-репозиторію з README.md та .gitignore.
Приклад запиту: «Створи мінімальний C++ Hello World для 409CSAD7».

Прочитай assets, потім виконай `python scripts/agent.py create-project`.
Вихід: src/main.cpp, src/add.cpp, include/add.hpp, docs/project.md.
main лише друкує Hello World!, add - окрема чиста функція для тесту.
Перевір: файли існують; docs/project.md містить команди складання і запуску;
початковий .gitignore і README.md описують проєкт.

Помилка: src/main.cpp уже відрізняється від assets. Інструмент має
відмовитися від перезапису і повернути 1. Повідом шлях конфлікту та зупинись.
Виправляй вихідний шаблон лише після пояснення зміни, щоб відтворення
залишалось узгодженим. Не видаляй файли користувача.
