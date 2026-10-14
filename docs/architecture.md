# Архітектура агента

Агент автоматизує відтворюваний цикл: створення C++ Hello World, налаштування
CMake/CTest, генерація CI та перевірка результату. Бізнес-логіка прикладу -
чиста функція `add(int, int)`; CLI виводить `Hello World!`.

## Компоненти

| Компонент | Файл | Відповідальність |
| --- | --- | --- |
| Manifest | `.github/agents/build-engineer.agent.md` | Роль, інструменти, обмеження, критерії успіху |
| Skill project-scaffold | `.github/skills/project-scaffold/SKILL.md` | Вихідні файли Hello World та інструкція запуску |
| Skill build-and-test | `.github/skills/build-and-test/SKILL.md` | CMake, юніт-тест, єдиний скрипт CI |
| Skill github-actions | `.github/skills/github-actions/SKILL.md` | Матриця трьох ОС та артефакти |
| Commands | `.github/prompts/*.prompt.md` | П'ять окремих операцій та init |
| Orchestrator | `.github/prompts/init.prompt.md` | git-init → create-project → create-build → create-actions → check |
| Інструмент | `scripts/agent.py` | Безпечне перенесення assets і виконання перевірок |

Стандартні формати GitHub Copilot: agent `.agent.md`, command `.prompt.md`,
skill `SKILL.md` із YAML frontmatter. Commands запускаються у Copilot Chat через
`/git-init`, `/create-project`, `/create-build`, `/create-actions`, `/check`, `/init`.
Шаблони в assets є ресурсами skills; у develop немає згенерованих src/tests/workflow.

## Дані та інваріанти

Вхід project-scaffold: `language=C++`, `project=409CSAD7`, `variant=1`.
Назва і варіант фіксовані для лабораторної; довільні мови не підтримуються.
Етапи передають наступному етапу конкретні файли, а не неявний стан моделі.
Операції генерації спочатку перевіряють усі конфлікти; тільки потім створюють
відсутні файли. Ідентичний файл пропускається. Змінений користувачем файл не
переписується: оркестратор показує шлях та завершується з ненульовим кодом.
Файли та директорії перевіряються проти кореня Git; symbolic links заборонені.

`check` не змінює код або конфігурацію: пише лише ігноровані build-артефакти,
перевіряє структуру, YAML, матрицю, Git ignore, збірку, BasicAddition та CLI.
Скрипт CI використовує `subprocess.run(..., check=True)`; перша помилка
зупиняє наступні кроки. Тести залишаються активними у Release: `assert` не
використовується. CTest додатково перевіряє точний stdout CLI.

`ci.yml` містить JSON-подання YAML (JSON є підмножиною YAML). Це дозволяє
перевіряти конфігурацію стандартним модулем `json` без окремої залежності.
Одна matrix job робить checkout, налаштовує Python, викликає тільки
`python scripts/ci.py` та зберігає hello і JUnit XML. Команди CMake належать
скрипту; не дублюються в workflow. `fail-fast: false` дає результат усіх ОС.

## Git-процес

`develop` - інструкції та ресурси агента; `feature/lab1-hello-world` -
згенерований перевірений проєкт. PR `lab1/finish` спрямований у develop.
`master` отримує перевірений результат після CI. Агент не виконує push,
merge, force push або зміну прав доступу самостійно.
