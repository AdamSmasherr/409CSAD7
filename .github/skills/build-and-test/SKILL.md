---
name: build-and-test
description: Налаштовує CMake CTest і BasicAddition для C++ проєкту лабораторної 1
---

# Складання і тестування

Застосовуй під час create-build після project-scaffold. Вхід:
src/main.cpp, src/add.cpp, include/add.hpp; CMake 3.20+ і C++17 compiler.
Приклад входу: «Додай CMake та CTest BasicAddition для функції add».

Прочитай assets, виконай `python scripts/agent.py create-build`.
Вихід: CMakeLists.txt, tests/test_add.cpp, tests/check_hello.cmake,
scripts/ci.py. Конфігурація однакова для single- та multi-config generators.
Не використовуй assert, бо Release може вимикати його через NDEBUG.
BasicAddition перевіряє додатні, від'ємні значення і нуль; CLI перевіряється
окремим CMake-скриптом за точним stdout та exit code.

Перевірка: `python scripts/ci.py`; очікуються hello, test_add,
build/test-results.xml та 2/2 успішних тестів.
Приклад помилки: немає cmake у PATH. Повідом передумову, не підмінюй
компіляцію текстовою перевіркою. При невдалому тесті не запускай upload.
