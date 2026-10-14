# Програмний проєкт

C++17 Hello World та окрема функція add. Build-залежності: CMake 3.20+,
компілятор C++17; CTest входить у CMake. Зовнішніх бібліотек C++ немає.

## Складання і тести

```text
python scripts/ci.py
```

Еквівалентні команди для ручного запуску:

```text
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release --parallel 2
ctest --test-dir build -C Release --output-on-failure --output-junit test-results.xml
```

## Запуск hello

Windows з Visual Studio: `build\Release\hello.exe`.
Linux/macOS зі стандартним generator: `./build/hello`.
Скрипт CI також запускає hello і перевіряє точний результат `Hello World!`.
У GitHub Actions артефакт `hello-<OS>` містить hello та test-results.xml;
Windows executable має розширення .exe. На Linux/macOS після розпакування
архіву за потреби виконати `chmod +x hello` перед запуском.
