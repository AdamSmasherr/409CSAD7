# Запуск і відтворення

## VS Code і Copilot

1. Відкрити клон репозиторію у VS Code.
2. Перевірити вхід у GitHub Copilot під AdamSmasherr.
3. У списку агентів Copilot Chat обрати build-engineer.
4. Виконати `/init`. Якщо slash-команда не відображається, відкрити
   `.github/prompts/init.prompt.md` і натиснути Run Prompt.
5. Переглянути створені файли та підсумок `check`.

## Відтворення з develop

```text
git clone --branch develop https://github.com/AdamSmasherr/409CSAD7.git
cd 409CSAD7
git switch -c feature/reproduce
python scripts/agent.py init
python scripts/agent.py init
python scripts/agent.py check
git status --short
git check-ignore build/CMakeCache.txt
```

Друга команда init має повторно пройти перевірки без зміни вихідних файлів.
Окремі команди: `python scripts/agent.py git-init`, `create-project`,
`create-build`, `create-actions`, `check`. Параметри вибираються безпосередньо
після agent.py, наприклад `python scripts/agent.py create-project`.

Якщо у Windows CMake не в PATH, для поточної PowerShell-сесії додати шлях
до `Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin` установленого
Visual Studio. CMake сам визначає встановлений Visual Studio generator.
Не потрібно змінювати глобальні налаштування системи.

## Демонстрація зупинки на помилці

У тимчасовому клоні змінити `return a + b` на `return a - b` у `src/add.cpp`.
Виконати `python scripts/agent.py check`: BasicAddition повинен завершитися
помилкою і процес має повернути ненульовий exit code. Відновити файл та
повторити check. `init` не має мовчки виправляти користувацькі зміни.

Записи запусків і збірки зберігати у `validation/`, відео - поза Git.
Токени, паролі, .env, приватні ключі та build/ ніколи не комітити.
