# Результати перевірки

Автор: Ільєв І. Р., КІ 409. Номер у списку 7, варіант 1.
Дата виконання: 14.10.2026. Усі результати отримано фактичними запусками.

## Локальна перевірка

Windows, Visual Studio 18 2026, MSVC 19.50.35730.0, CMake 4.2.3-msvc3.
Команда `python scripts/agent.py check` успішно виконує configure, build
Release, CTest та запуск build/Release/hello.exe.

```text
BasicAddition ................ Passed
HelloWorldOutput ............. Passed
100% tests passed, 0 tests failed out of 2
Hello World!
CI PASSED
CHECK PASSED: structure, workflow, Git ignore, build and tests
SUCCESS: check
```

## Відтворення і негативні перевірки

| Перевірка | Фактичний результат |
| --- | --- |
| Клон develop без src/tests/workflow → init | Проєкт створено, build і тести успішні |
| Другий init | 34 SHA-256 хеші файлів ідентичні |
| add змінено на віднімання в тимчасовому клоні | BasicAddition fails, check exit 1 |
| init на зміненому source | create-project повідомляє Conflict; create-build не запускається; файл збережено |
| macos-latest видалено з копії workflow | check exit 1 до збірки |
| Відновлені source і workflow | check exit 0, 2/2 tests passed |
| git check-ignore | build/CMakeCache.txt, .env, validation/log.txt ігноруються |
| Завантажений CI hello.exe | Exit 0; stdout рівно Hello World! з переводом рядка |

## GitHub Actions

Перший перевірений run:
https://github.com/AdamSmasherr/409CSAD7/actions/runs/38626066115

| Runner | Compiler | Тести | Час BasicAddition / HelloWorldOutput |
| --- | --- | --- | --- |
| ubuntu-latest | GNU 13.3.0 | 2/2 passed | 0.00213924 / 0.00541351 с |
| windows-latest | MSVC 19.51.36260.0 | 2/2 passed | 0.0151152 / 0.031688 с |
| macos-latest | AppleClang 21.0.0.21000101 | 2/2 passed | 0.00230642 / 0.00904579 с |

Перевірено JUnit XML і три artifacts: hello-ubuntu-latest,
hello-windows-latest, hello-macos-latest. Артефакти містять виконуваний
hello і test-results.xml. Сирі результати завантажено локально у validation/;
цей каталог не відстежується Git.

Остаточний CI після оновлення Actions:
https://github.com/AdamSmasherr/409CSAD7/actions/runs/38627417827
Усі три jobs успішні, загальна тривалість 47 с, створено три artifacts.
JUnit BasicAddition / HelloWorldOutput: Linux 0.00183151 / 0.00424143 с;
Windows 0.0168929 / 0.0332156 с; macOS 0.00247046 / 0.00882758 с.

Pull request lab1/finish, feature/lab1-hello-world → develop:
https://github.com/AdamSmasherr/409CSAD7/pull/1
CI події pull_request також успішний на трьох ОС:
https://github.com/AdamSmasherr/409CSAD7/actions/runs/38627550630
Гілка feature містить повний перевірений результат; develop зберігає лише
агента, skills, commands та ресурси для відтворення.

## Сценарій відеодемонстрації

1. Показати профіль AdamSmasherr, активний Copilot Student і відповідь у VS Code.
2. Показати develop, manifest, три skills і шість prompt commands.
3. Виконати init у новій feature-гілці, потім повторити init і check.
4. Запустити hello.exe та показати BasicAddition і HelloWorldOutput.
5. У тимчасовому клоні замінити a+b на a-b, показати check exit 1.
6. Відновити файл, показати успішний check, GitHub Actions та PR lab1/finish.

Відеозапис демонстрації студент подає окремо до матеріалів захисту.
