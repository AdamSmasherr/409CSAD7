---
name: check
description: Перевіряє структуру збірку тести YAML і Git
agent: build-engineer
---

# check

Передумови: Усі етапи генерації завершені; Git, CMake і compiler доступні.

Дії: Не змінюй вихідні файли. Перевір required-файли, YAML у JSON-поданні, матрицю, Git ignore. Запусти configure/build/CTest/hello. Build пишеться лише в ігнорований build/.

Виконай `python scripts/agent.py check` із кореня репозиторію.

Очікуваний результат: Нових вихідних файлів немає; build/hello, build/test-results.xml.
Перевірка: python scripts/agent.py check.
Помилка: Будь-який провал: повідом точний етап і ненульовий код; не заявляй про успіх.
Після помилки зупинись, покажи stderr та exit code. Повторний запуск не
переписує файли користувача й не дублює конфігурацію. Не роби commit/push.

