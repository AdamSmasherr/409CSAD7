---
name: create-build
description: Налаштовує CMake і CTest через build-and-test
agent: build-engineer
---

# create-build

Передумови: Успішний create-project; CMake 3.20+; compiler C++17.

Дії: Прочитай і застосуй skill build-and-test. Створи конфігурацію, тести та scripts/ci.py.

Skill: [.github/skills/build-and-test/SKILL.md](../skills/build-and-test/SKILL.md).

Виконай `python scripts/agent.py create-build` із кореня репозиторію.

Очікуваний результат: CMakeLists.txt, tests/test_add.cpp, tests/check_hello.cmake, scripts/ci.py.
Перевірка: python scripts/ci.py.
Помилка: CMake не знайдений або конфлікт конфігурації; при провалі тестів зупинись.
Після помилки зупинись, покажи stderr та exit code. Повторний запуск не
переписує файли користувача й не дублює конфігурацію. Не роби commit/push.

