---
name: github-actions
description: Створює матричний GitHub Actions CI для C++ лабораторної на трьох ОС
---

# GitHub Actions

Застосовуй під час create-actions після build-and-test. Вхід: scripts/ci.py
та локально перевірений CMake-проєкт. Приклад: «Додай CI на ubuntu-latest,
windows-latest та macos-latest із виконуваними артефактами».

Прочитай assets, виконай `python scripts/agent.py create-actions`.
Вихід: .github/workflows/ci.yml. Workflow є YAML у JSON-поданні: перевіряється
стандартним json parser, без PyYAML. Зберігай одну matrix job, три ОС,
push на feature/**/develop/master, pull_request на develop/master,
workflow_dispatch, checkout, setup-python, запуск scripts/ci.py і upload.

Перевір `python scripts/agent.py check`; у GitHub дочекайся результату всіх
трьох ОС та завантаж hello і JUnit artifacts. Не називай CI успішним без
результату реального workflow run.
Типова помилка: одна ОС пропущена або run дублює CMake-команди. check має
завершитися помилкою. Виправ шаблон workflow та повтори перевірку.
