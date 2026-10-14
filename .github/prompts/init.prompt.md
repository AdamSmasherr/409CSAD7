---
name: init
description: Послідовно створює і перевіряє весь проєкт лабораторної 1
agent: build-engineer
---

# Оркестратор init

Передумови: окремий каталог Git-репозиторію, README.md, три skills із assets,
Python 3.10+, Git, CMake 3.20+ та C++17 compiler. Прочитай manifest агента
і docs/architecture.md до запуску. Номер у списку 7; варіант 1.

Послідовність commands і skills:

1. git-init - перевірка репозиторію та .gitignore.
2. create-project - skill project-scaffold, передає src/ та include/.
3. create-build - skill build-and-test, передає CMake, tests і ci.py.
4. create-actions - skill github-actions, передає CI workflow.
5. check - структура, YAML, Git ignore, складання, CTest, запуск hello.

Виконай `python scripts/agent.py init`. Це інструмент оркестрації всіх
п'яти команд; не пропускай кінцевий check. При ненульовому exit code
негайно зупинись та повідом етап, stderr, причину й шлях проблемного файла.
Не запускай наступні commands і не заявляй про успіх.

Результат: повний C++ проєкт, два успішні тести та виконуваний hello.
Перевірка: повтори `python scripts/agent.py init`, підтвердь відсутність
перезапису згенерованих файлів і успішний check. Окремо виконай
`git status --short` та `git check-ignore build/CMakeCache.txt`.
Build і локальні логи не комітити. GitHub Actions перевіряй окремо за
реальним run; локальний успіх не доводить успіх Windows/Linux/macOS CI.

Типова помилка: відмінний src/add.cpp. Повторний init має зупинитися
на create-project до створення конфігурації; не виправляй файл мовчки.
Жодних автоматичних комітів, push, merge, видалень або force push.

