# Лабораторна робота 1

**Автор:** Ільєв І. Р. • **Група:** КІ 409 • **Номер у списку:** 7.
**Варіант:** 1 (циклічний вибір серед шести варіантів: `(7 - 1) % 6 + 1`).

Спеціалізований AI-агент GitHub Copilot створює кросплатформний Hello World
на C++17 із CMake, CTest та GitHub Actions для Windows, Linux і macOS.

## Запуск агента

Відкрийте репозиторій у VS Code з активним GitHub Copilot Student.
У Copilot Chat оберіть агента **build-engineer** та виконайте `/init`.
Prompt-файли знаходяться в `.github/prompts/`, skills - у `.github/skills/`.
Агент використовує перевірений детермінований інструмент:

```text
python scripts/agent.py init
python scripts/agent.py check
```

Передумови: Python 3.10+, Git, CMake 3.20+ та компілятор C++17.
CMake/CTest мають бути доступні в PATH. Windows: встановлений Visual Studio
з компонентом Desktop development with C++.

Гілка `develop` містить агента, його skills, команди та шаблони.
Команда `init` відтворює приклад у новій `feature/...` гілці без автоматичних
комітів або публікації. Повторний запуск зберігає файли; конфлікт зупиняє процес.

## Документація

- [Архітектура](docs/architecture.md)
- [Точні команди запуску](docs/usage.md)
- [Журнал роботи з AI](docs/ai-log.md)
- [Результати перевірки](docs/verification.md)

Після генерації інструкція запуску виконуваного `hello` знаходиться в `docs/project.md`.
