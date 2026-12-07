Міністерство освіти і науки України

НАЦІОНАЛЬНИЙ УНІВЕРСИТЕТ «ЛЬВІВСЬКА ПОЛІТЕХНІКА»

Кафедра СКС

Лабораторна робота №3

З дисципліни “Автоматизоване проєктування комп’ютерних систем”

На тему: «Розробка та верифікація послідовних комунікаційних протоколів на ПЛІС (UART мовою VHDL)»

Варіант – 7

Виконав:

ст. гр. КІ-409

Ільєв І. Р.

Прийняв:

Ткачук Т. І.


---

1 Мета роботи та індивідуальне завдання

Мета роботи - набути навичок проєктування UART на ПЛІС, опису апаратури мовою VHDL, функціональної верифікації та аналізу ресурсів і часових характеристик після синтезу.

За номером 7 у списку я обрав варіант 7: протокол UART, мова VHDL. Спочатку я реалізував та перевірив апаратну модель, виконав синтез і трасування, після чого створив цей звіт. Усі наведені результати отримані з журналів фактичних запусків.

| Параметр | Прийняте значення |
| Формат кадру | 8N1: 8 бітів, без парності, 1 стоп-біт |
| Порядок передавання | LSB first, молодший біт першим |
| Системний clock | 12 МГц, період 83,333333 нс |
| Задана швидкість | 115200 бод |
| Мова опису | VHDL-2008 |
| Ціль синтезу | Lattice iCE40 HX8K, корпус CT256 |

Конкретної моделі ПЛІС або плати у завданні не визначено. Для відтворюваного аналізу я використав iCE40 HX8K. Призначення ніжок автоматичне; фізичне завантаження на плату не проводив.

Розрахунок дільника та швидкості

```text
N = round(12 000 000 / 115 200) = 104
B_actual = 12 000 000 / 104 = 115 384,615 бод
Error = (B_actual / 115 200 - 1) * 100% = +0,16026%
T_bit = 104 / 12 МГц = 8,666667 мкс
T_frame = 10 * T_bit = 86,666667 мкс
```

UART не передає окремий тактовий сигнал. У стані спокою лінія має рівень 1; стартовий біт - 0, після нього передаються вісім бітів даних і стоп-біт 1. Дільник реалізований лічильником системних тактів, тому окремого внутрішнього clock немає.


---

2 Архітектура та діаграми станів

Я розділив модуль на uart_tx, uart_rx та uart_top, який з’єднує паралельні й послідовні порти. Tx і Rx працюють незалежно, тому інтерфейс підтримує одночасне передавання та приймання. Усі регістри використовують один системний clk.

Рисунок 1 - FSM передавача UART

![Рисунок 1 - FSM передавача UART](images/fsm_tx.png)

У стані IDLE передавач приймає start і фіксує data_in. Стартовий, кожний інформаційний та стоповий біти утримуються рівно 104 такти. Після повного стоп-біта формується done тривалістю один такт; запити під час busy ігноруються.

Рисунок 2 - FSM приймача UART

![Рисунок 2 - FSM приймача UART](images/fsm_rx.png)

Асинхронний rxd проходить через rx_meta та rx_sync. Приймач перевіряє старт через половину біта, а дані й стоп - через повні бітові інтервали. Низький стоп формує frame_error без valid. Стан RECOVER очікує повернення лінії до 1, щоб тривалий break не створював повторних кадрів.


---

3 Інтерфейс та функціональна верифікація

| Сигнали | Призначення та умова використання |
| clk, reset | Один системний clock; reset синхронний, активний 1. |
| tx_start, tx_data | Однотактовий start приймається за tx_busy=0. Байт фіксується. |
| txd, tx_busy, tx_done | Послідовний вихід, ознака зайнятості та однотактове завершення. |
| rxd, rx_data | Асинхронний вхід і останній коректно прийнятий байт. |
| rx_valid, rx_error | Взаємовиключні однотактові імпульси результату. |
| rx_busy | Приймач перевіряє або приймає кадр, чи очікує завершення break. |

Тестбенч формує clk і reset, перевіряє вихід Tx незалежним побітовим декодером та подає кадри на Rx від окремого джерела. У loopback я перевірив усі 256 значень байта. Для зовнішнього джерела задав фазовий зсув відносно clk та змінював тривалість біта.

| Перевірка | Фактичний результат |
| Reset та idle | PASS, txd=1, Tx/Rx не зайняті |
| Усі байти 00-FF | 256/256 PASS, дані й порядок бітів правильні |
| Тривалість кадру Tx | Рівно 10×104 системних тактів |
| Запит під час busy | Проігнорований, зафіксований байт не змінено |
| Незалежний Rx | 96 і 3C прийняті без додаткової паузи між кадрами |
| Період біта 98% і 102% | 55 і AA прийняті, PASS |
| Хибний старт | Імпульс 1/4 біта відкинутий без подій |
| Поганий стоп та break | Одна очікувана помилка, потім C3 прийнятий |
| Reset під час Tx/Rx | Переривання без подій; E7 і Tx 5A після reset - PASS |

```text
SUMMARY received=263 completed=257 expected_errors=1
ALL TESTS PASSED
simulation stopped @23348291853453fs
```

Підсумок: 263 коректно прийняті кадри, 257 завершених передач і одна навмисно створена помилка. Модельований час - 23,348292 мс. Монітор також перевіряє однотактовість valid, error і done та забороняє одночасні valid і error.


---

4 Осцилограми симуляції

Нижче наведені знімки GTKWave із фактичного VCD симуляції. Для читабельності я обрізав порожні частини вікон; повні оригінали збережено в images. Скорочені VCD містять незмінені значення сигналів із вибраних інтервалів; час у кожному вікні починається з нуля.

Рисунок 3 - GTKWave, передавання A5 та приймання A5 у loopback

![Рисунок 3 - GTKWave, передавання A5 та приймання A5 у loopback](images/gtkwave_loopback.png)

На рисунку 3 кадр починається приблизно на 2 мкс. Для A5 послідовність даних LSB first: 1, 0, 1, 0, 0, 1, 0, 1. Приймач оновлює rx_data з A4 до A5 і формує rx_valid; передавач завершує повний кадр через 86,667 мкс. Повторний start під час busy не перезапускає передавання.

Рисунок 4 - GTKWave, незалежне джерело передає 96 і 3C

![Рисунок 4 - GTKWave, незалежне джерело передає 96 і 3C](images/gtkwave_rx.png)

На рисунку 4 два сусідні кадри прийнято як 96 та 3C. Rx не використовує внутрішній таймер передавача, тому цей тест перевіряє незалежну роботу приймання. Джерело починає кадри між фронтами системного clock.

Рисунок 5 - Графік із VCD, десять періодів clk на початку старт-біта

![Рисунок 5 - Графік із VCD, десять періодів clk на початку старт-біта](images/vcd_clock.png)

Збільшений фрагмент показує період clk 83,333334 нс у тестбенчі. Під час стартового біта txd=0, tx_busy=1. Невелике округлення періоду на рівні фемтосекунд потрібне лише для дискретної шкали часу симулятора.


---

5 Помилки кадру та відновлення

Рисунок 6 - Графік із VCD, помилковий стоп-біт і відновлення приймання

![Рисунок 6 - Графік із VCD, помилковий стоп-біт і відновлення приймання](images/vcd_error.png)

На рисунку 6 після хибного старту я подав байт 00 з низьким стоп-бітом і продовжив утримувати лінію у 0. Близько 90 мкс формується rx_error; rx_valid залишається 0, а rx_data зберігає попереднє значення AA. Під час подальшого break повторних помилок і байтів немає.

Після повернення rxd до 1 приймач переходить із RECOVER до IDLE. Наступний коректний кадр C3 оновлює rx_data та формує rx_valid приблизно на 298 мкс. Права межа рисунка також містить початок наступного тесту скидання.

Перевірка розбіжності швидкостей

Для окремих кадрів я задав T_bit=0,98×T_nominal і T_bit=1,02×T_nominal. Це відповідає швидкостям приблизно +2,041% та -1,961% від локальної швидкості UART. Тестові байти 55 і AA прийнято правильно. Цей результат підтверджує саме випробувані режими, а не довільну допустиму похибку для всіх умов.

Скидання під час одночасного обміну

Тест запускає Tx і приймання зовнішнього кадру, потім активує reset через три біти. Після скидання txd повертається до 1, обидва busy скидаються. Незавершені кадри не формують done, valid або error. Після відновлення окремо перевірено приймання E7 і loopback передавання 5A.

Відтворюваність осцилограм

| Вікно | Час у повному VCD, мкс |
| loopback_a5 | 14395,291782 - 14487,291782 |
| independent_rx | 22352,308846 - 22534,308846 |
| framing_recovery | 22723,208516 - 23033,208516 |

Повний VCD створює GHDL; скрипт figures.py лише вибирає інтервали та переносить їх початок у нуль. Числові часові межі збережено в results/windows/windows.json. Журнал results/simulation.log містить результати кожної автоматичної перевірки.


---

6 Синтез та використання ресурсів

Я виконав послідовність GHDL synth → технологічне відображення Yosys synth_ice40 → розміщення та трасування nextpnr-ice40. Verilog-файл у цьому потоці є автоматично отриманим нетлістом із мого VHDL-коду, а не окремою реалізацією UART. Після синтезу перевірка check -assert завершилася успішно.

| Елемент після синтезу | Кількість |
| SB_LUT4 | 97 |
| SB_DFFESR | 42 |
| SB_DFFSR | 12 |
| Усього тригерів | 54 |
| SB_CARRY | 12 |

| Ресурс після трасування | Використано | Доступно | Частка |
| Логічні комірки LC | 130 | 7680 | 1,69% |
| Блоки RAM | 0 | 32 | 0% |
| PLL | 0 | 2 | 0% |
| Глобальні буфери SB_GB | 2 | 8 | 25% |
| Порти SB_IO | 26 | 206 | 12,62% |

LUT і тригери можуть спільно використовувати одну логічну комірку, тому їх не слід просто додавати для оцінки LC. nextpnr також використовує комірки для узгодження ланцюгів перенесення. Один глобальний буфер обслуговує clk, другий - мережу reset.

Аналіз часових характеристик

| Показник | Значення після трасування |
| Ціль та seed | HX8K CT256, seed=7 |
| Задана частота | 12,00 МГц, період 83,333 нс |
| Fmax внутрішнього clock | 155.86035 МГц |
| Критичний період | 6.416000 нс |
| Критичний шлях | rx.count[3] → логіка enable → rx.count |
| Складові затримки | 2,23 нс логіки + 4,19 нс трасування |
| Запас періоду при 12 МГц | 76.917 нс |
| Перевірка обмеження | PASS at 12.00 MHz |

```text
Max frequency for clock 'clk$SB_IO_IN_$glb_clk':
155.86 MHz (PASS at 12.00 MHz)
1 warning, 0 errors
Program finished normally.
```


---

7 Оцінка результатів та порядок запуску

Отримане Fmax перевищує потрібні 12 МГц у 12.99 раза. Отже, внутрішні синхронні шляхи задовольняють вибране тактування, а дільник 104 формує потрібну швидкість UART з похибкою +0,16026%. Fmax не є безпосередньо швидкістю UART: при зміні clk потрібно перерахувати дільник та повторити перевірку.

Часовий результат стосується конкретного кристала, seed і отриманого розміщення. Через відсутність заданої плати я не визначав її затримки вводу/виводу та не робив прив’язки ніжок. Це аналіз реалізованої логіки, а не підтвердження timing зовнішніх з’єднань або роботи на фізичному обладнанні.

У журналі nextpnr одне попередження: PCF не заданий, тому ніжки обрано автоматично. GHDL попереджає, що атрибут ASYNC_REG не обробляється. Два каскади rx_meta/rx_sync залишаються у моделі й нетлісті, але використаний потік не гарантує їх спеціального фізичного розміщення; оцінювання MTBF не проводив.

Відтворення результату

Потрібні GHDL 6.0.0, Python 3.10+, Yosys і nextpnr-ice40. Використаний пакет OSS CAD Suite має дату 2026-10-21. Точні версії, команди, SHA256 завантажень та інструкції є в README.md і results/versions.json. З каталогу lab3:

```text
python scripts/run.py --synth
# Windows із локальними інструментами:
python scripts/run.py --tools D:/Code/labs/.lab3-tools --synth
```

Симулятор формує results/uart.vcd і simulation.log. Скрипт завершується з помилкою при провалі assertion або timing. Для перегляду я відкривав VCD у GTKWave. Паралельний споживач має зчитувати rx_data в такт rx_valid: буфер FIFO не реалізований.

Висновок

Я розробив UART 8N1 мовою VHDL для варіанта 7, окремо реалізував передавач і приймач та перевірив їх автоматичним тестбенчем. Усі 256 значень байта передаються і приймаються правильно; обробка хибного старту, неправильного стоп-біта, break і reset відповідає прийнятій архітектурі. Синтезований проєкт використовує 97 LUT і 54 тригери, після трасування займає 130 LC. Fmax 155,86 МГц забезпечує роботу від системного clock 12 МГц.

Практичні файли збережено в гілці feature/develop/3-uart-vhdl репозиторію 409CSAD7. У методичці для task3.pdf назва PR задана як lab2/testbench; її збережено буквально. Схвалення викладача, злиття в develop і захист лабораторної не входять до результатів наведених локальних запусків.

Використані джерела

1. task3.pdf. Методичні вказівки до лабораторної роботи III, стор. 1-4.

2. GHDL. Synthesis: https://ghdl.github.io/ghdl/using/Synthesis.html

3. OSS CAD Suite: https://github.com/YosysHQ/oss-cad-suite-build

4. Власні результати: simulation.log, yosys.log, nextpnr.log, timing.json.


---

Додаток А Передавач UART

rtl/uart_tx.vhd   Рядки 1-49

```text
  1  library ieee;
  2  use ieee.std_logic_1164.all;
  3
  4  -- UART 8N1 transmitter. All logic uses clk; no generated clock is used.
  5  entity uart_tx is
  6    generic (CLKS_PER_BIT : positive := 104);
  7    port (
  8      clk, reset : in std_logic; -- Synchronous active-high reset.
  9      start : in std_logic;     -- One-cycle request, accepted only when idle.
 10      data_in : in std_logic_vector(7 downto 0);
 11      txd : out std_logic;      -- Idle high, LSB first.
 12      busy, done : out std_logic
 13    );
 14  end entity;
 15
 16  architecture rtl of uart_tx is
 17    type state_t is (IDLE, START_BIT, DATA_BITS, STOP_BIT);
 18    signal state : state_t := IDLE;
 19    signal count : natural range 0 to CLKS_PER_BIT-1 := 0;
 20    signal bit_index : natural range 0 to 7 := 0;
 21    signal payload : std_logic_vector(7 downto 0) := (others => '0');
 22  begin
 23    assert CLKS_PER_BIT >= 4 report "CLKS_PER_BIT must be >= 4" severity failure;
 24    busy <= '0' when state = IDLE else '1';
 25    txd <= '0' when state = START_BIT else
 26           payload(bit_index) when state = DATA_BITS else '1';
 27
 28    process(clk)
 29    begin
 30      if rising_edge(clk) then
 31        done <= '0';
 32        if reset = '1' then
 33          state <= IDLE;
 34          count <= 0;
 35          bit_index <= 0;
 36          payload <= (others => '0');
 37        else
 38          case state is
 39            when IDLE =>
 40              count <= 0;
 41              if start = '1' then
 42                payload <= data_in; -- Further input changes cannot alter frame.
 43                bit_index <= 0;
 44                state <= START_BIT;
 45              end if;
 46            when START_BIT | DATA_BITS | STOP_BIT =>
 47              if count = CLKS_PER_BIT-1 then
 48                count <= 0;
 49                case state is
```


---

Додаток А Передавач UART продовження

rtl/uart_tx.vhd   Рядки 50-69

```text
 50                  when START_BIT => state <= DATA_BITS;
 51                  when DATA_BITS =>
 52                    if bit_index = 7 then
 53                      state <= STOP_BIT;
 54                    else
 55                      bit_index <= bit_index + 1;
 56                    end if;
 57                  when STOP_BIT =>
 58                    state <= IDLE;
 59                    done <= '1';
 60                  when others => null;
 61                end case;
 62              else
 63                count <= count + 1;
 64              end if;
 65          end case;
 66        end if;
 67      end if;
 68    end process;
 69  end architecture;
```


---

Додаток Б Приймач UART

rtl/uart_rx.vhd   Рядки 1-49

```text
  1  library ieee;
  2  use ieee.std_logic_1164.all;
  3
  4  -- UART 8N1 receiver with independent bit timer and start validation.
  5  entity uart_rx is
  6    generic (CLKS_PER_BIT : positive := 104);
  7    port (
  8      clk, reset : in std_logic; -- Synchronous active-high reset.
  9      rxd : in std_logic;        -- Asynchronous external serial input.
 10      data_out : out std_logic_vector(7 downto 0);
 11      valid, frame_error, busy : out std_logic
 12    );
 13  end entity;
 14
 15  architecture rtl of uart_rx is
 16    type state_t is (IDLE, START_BIT, DATA_BITS, STOP_BIT, RECOVER);
 17    signal state : state_t := IDLE;
 18    signal rx_meta, rx_sync : std_logic := '1';
 19    attribute ASYNC_REG : string;
 20    attribute ASYNC_REG of rx_meta, rx_sync : signal is "TRUE";
 21    signal count : natural range 0 to CLKS_PER_BIT-1 := 0;
 22    signal bit_index : natural range 0 to 7 := 0;
 23    signal payload : std_logic_vector(7 downto 0) := (others => '0');
 24  begin
 25    assert CLKS_PER_BIT >= 4 report "CLKS_PER_BIT must be >= 4" severity failure;
 26    busy <= '0' when state = IDLE else '1';
 27
 28    process(clk)
 29    begin
 30      if rising_edge(clk) then
 31        -- The state machine reads only the second synchronization stage.
 32        rx_meta <= rxd;
 33        rx_sync <= rx_meta;
 34        valid <= '0';
 35        frame_error <= '0';
 36        if reset = '1' then
 37          rx_meta <= '1';
 38          rx_sync <= '1';
 39          state <= IDLE;
 40          count <= 0;
 41          bit_index <= 0;
 42          payload <= (others => '0');
 43          data_out <= (others => '0');
 44        else
 45          case state is
 46            when IDLE =>
 47              if rx_sync = '0' then
 48                count <= CLKS_PER_BIT/2-1;
 49                state <= START_BIT;
```


---

Додаток Б Приймач UART продовження

rtl/uart_rx.vhd   Рядки 50-92

```text
 50              end if;
 51            when START_BIT =>
 52              if count /= 0 then
 53                count <= count - 1;
 54              elsif rx_sync = '0' then
 55                count <= CLKS_PER_BIT-1;
 56                bit_index <= 0;
 57                state <= DATA_BITS;
 58              else
 59                state <= IDLE; -- Short low pulse is a false start.
 60              end if;
 61            when DATA_BITS =>
 62              if count /= 0 then
 63                count <= count - 1;
 64              else
 65                payload(bit_index) <= rx_sync;
 66                count <= CLKS_PER_BIT-1;
 67                if bit_index = 7 then
 68                  state <= STOP_BIT;
 69                else
 70                  bit_index <= bit_index + 1;
 71                end if;
 72              end if;
 73            when STOP_BIT =>
 74              if count /= 0 then
 75                count <= count - 1;
 76              elsif rx_sync = '1' then
 77                data_out <= payload;
 78                valid <= '1';
 79                state <= IDLE;
 80              else
 81                frame_error <= '1';
 82                state <= RECOVER; -- A held-low break must not create frames.
 83              end if;
 84            when RECOVER =>
 85              if rx_sync = '1' then
 86                state <= IDLE;
 87              end if;
 88          end case;
 89        end if;
 90      end if;
 91    end process;
 92  end architecture;
```


---

Додаток В Верхній рівень

rtl/uart_top.vhd   Рядки 1-29

```text
  1  library ieee;
  2  use ieee.std_logic_1164.all;
  3
  4  -- Full-duplex UART. Parallel data is consumed when rx_valid is asserted.
  5  -- There is no receive FIFO: the consumer must sample each valid pulse.
  6  entity uart_top is
  7    generic (CLKS_PER_BIT : positive := 104);
  8    port (
  9      clk, reset, tx_start : in std_logic;
 10      tx_data : in std_logic_vector(7 downto 0);
 11      txd, tx_busy, tx_done : out std_logic;
 12      rxd : in std_logic;
 13      rx_data : out std_logic_vector(7 downto 0);
 14      rx_valid, rx_error, rx_busy : out std_logic
 15    );
 16  end entity;
 17
 18  architecture rtl of uart_top is
 19  begin
 20    tx : entity work.uart_tx
 21      generic map (CLKS_PER_BIT => CLKS_PER_BIT)
 22      port map (clk => clk, reset => reset, start => tx_start,
 23        data_in => tx_data, txd => txd, busy => tx_busy, done => tx_done);
 24    rx : entity work.uart_rx
 25      generic map (CLKS_PER_BIT => CLKS_PER_BIT)
 26      port map (clk => clk, reset => reset, rxd => rxd,
 27        data_out => rx_data, valid => rx_valid,
 28        frame_error => rx_error, busy => rx_busy);
 29  end architecture;
```


---

Додаток Г Тестбенч

tb/tb_uart.vhd   Рядки 1-49

```text
  1  library ieee;
  2  use ieee.std_logic_1164.all;
  3  use ieee.numeric_std.all;
  4  use std.env.all;
  5
  6  -- Self-checking testbench; serial source/decoder are independent of RTL FSMs.
  7  entity tb_uart is end entity;
  8  architecture sim of tb_uart is
  9    constant CLK_PERIOD : time := 83.333334 ns; -- 12 MHz to time resolution.
 10    constant N : positive := 104;
 11    constant BIT_TIME : time := CLK_PERIOD*N;
 12    signal clk : std_logic := '0';
 13    signal reset : std_logic := '1';
 14    signal tx_start, tx_busy, tx_done, txd : std_logic := '0';
 15    signal tx_data, rx_data : std_logic_vector(7 downto 0) := (others => '0');
 16    signal serial_in : std_logic := '1';
 17    signal loopback : boolean := true;
 18    signal rxd, rx_valid, rx_error, rx_busy : std_logic;
 19    signal received, errors, completed : natural := 0;
 20    signal last_data : std_logic_vector(7 downto 0) := (others => '0');
 21  begin
 22    clk <= not clk after CLK_PERIOD/2;
 23    rxd <= txd when loopback else serial_in;
 24    dut : entity work.uart_top generic map (CLKS_PER_BIT => N)
 25      port map (clk, reset, tx_start, tx_data, txd, tx_busy, tx_done,
 26                rxd, rx_data, rx_valid, rx_error, rx_busy);
 27
 28    monitor : process
 29      variable prev_valid, prev_error, prev_done : std_logic := '0';
 30    begin
 31      wait until rising_edge(clk);
 32      wait for 1 ns; -- Observe outputs after registered/delta updates.
 33      assert not (rx_valid = '1' and rx_error = '1')
 34        report "valid and error overlap" severity failure;
 35      assert not (rx_valid = '1' and prev_valid = '1')
 36        report "valid wider than one clock" severity failure;
 37      assert not (rx_error = '1' and prev_error = '1')
 38        report "error wider than one clock" severity failure;
 39      assert not (tx_done = '1' and prev_done = '1')
 40        report "done wider than one clock" severity failure;
 41      if rx_valid = '1' then
 42        received <= received + 1;
 43        last_data <= rx_data;
 44      end if;
 45      if rx_error = '1' then errors <= errors + 1; end if;
 46      if tx_done = '1' then completed <= completed + 1; end if;
 47      prev_valid := rx_valid;
 48      prev_error := rx_error;
 49      prev_done := tx_done;
```


---

Додаток Г Тестбенч продовження

tb/tb_uart.vhd   Рядки 50-98

```text
 50    end process;
 51
 52    stimulus : process
 53      -- Send a complete external frame, including optional malformed stop.
 54      procedure send_rx(value : natural; period : time := BIT_TIME;
 55                        stop_value : std_logic := '1') is
 56        variable bits : std_logic_vector(7 downto 0);
 57      begin
 58        bits := std_logic_vector(to_unsigned(value, 8));
 59        serial_in <= '0'; wait for period;
 60        for i in 0 to 7 loop
 61          serial_in <= bits(i); wait for period;
 62        end loop;
 63        serial_in <= stop_value; wait for period;
 64      end procedure;
 65
 66      procedure expect_rx(value : natural; old_count : natural) is
 67      begin
 68        wait for 6*CLK_PERIOD;
 69        assert received = old_count+1
 70          report "Rx event count mismatch for " & integer'image(value)
 71          severity failure;
 72        assert last_data = std_logic_vector(to_unsigned(value, 8))
 73          report "Rx payload mismatch for " & integer'image(value)
 74          severity failure;
 75      end procedure;
 76
 77      -- Decode every transmitted bit independently and check loopback result.
 78      procedure check_tx(value : natural; inject_busy : boolean := false) is
 79        variable bits : std_logic_vector(7 downto 0);
 80        variable old_rx, old_done : natural;
 81        variable t_start : time;
 82      begin
 83        old_rx := received; old_done := completed;
 84        bits := std_logic_vector(to_unsigned(value, 8));
 85        wait until falling_edge(clk);
 86        tx_data <= bits; tx_start <= '1';
 87        wait until falling_edge(txd) for 2*CLK_PERIOD;
 88        assert txd = '0' report "Tx did not start" severity failure;
 89        t_start := now;
 90        wait until falling_edge(clk);
 91        tx_start <= '0'; tx_data <= not bits;
 92        wait for BIT_TIME/2 - (now-t_start);
 93        assert txd = '0' and tx_busy = '1'
 94          report "Invalid start bit or busy" severity failure;
 95        if inject_busy then tx_start <= '1'; end if;
 96        for i in 0 to 7 loop
 97          wait for BIT_TIME;
 98          assert txd = bits(i)
```


---

Додаток Г Тестбенч продовження

tb/tb_uart.vhd   Рядки 99-147

```text
 99            report "Tx bit order/data mismatch" severity failure;
100          tx_start <= '0';
101        end loop;
102        wait for BIT_TIME;
103        assert txd = '1' and tx_busy = '1'
104          report "Invalid stop bit" severity failure;
105        -- Completion must occur exactly after 10 full bit periods.
106        wait until tx_done = '1' for BIT_TIME;
107        assert tx_done = '1' and now-t_start = 10*BIT_TIME
108          report "Tx frame duration mismatch" severity failure;
109        wait for 6*CLK_PERIOD;
110        assert completed = old_done+1 and tx_busy = '0'
111          report "Tx completion mismatch" severity failure;
112        assert received = old_rx+1 and last_data = bits
113          report "Loopback mismatch" severity failure;
114      end procedure;
115      variable before_rx, before_error, before_done : natural;
116    begin
117      wait for 6*CLK_PERIOD;
118      wait until falling_edge(clk); reset <= '0';
119      wait for 4*CLK_PERIOD;
120      assert txd = '1' and tx_busy = '0' and rx_busy = '0'
121        report "Reset/idle state mismatch" severity failure;
122      report "TEST reset/idle PASS";
123
124      for value in 0 to 255 loop
125        check_tx(value, value = 165);
126      end loop;
127      assert errors = 0 report "Unexpected loopback error" severity failure;
128      report "TEST exhaustive Tx decoder + Rx loopback: 256/256 PASS";
129      report "TEST busy request ignored and input data latched PASS";
130
131      loopback <= false; wait for 2*BIT_TIME + 17 ns;
132      -- Consecutive frames have no extra idle gap, with different payloads.
133      before_rx := received;
134      send_rx(150); send_rx(60);
135      expect_rx(60, before_rx+1);
136      report "TEST independent asynchronous Rx, adjacent frames PASS";
137
138      before_rx := received;
139      wait for 19 ns; send_rx(85, BIT_TIME*98/100);
140      expect_rx(85, before_rx);
141      before_rx := received;
142      wait for BIT_TIME + 31 ns; send_rx(170, BIT_TIME*102/100);
143      expect_rx(170, before_rx);
144      report "TEST external bit periods -2% and +2% PASS";
145
146      before_rx := received; before_error := errors;
147      serial_in <= '0'; wait for BIT_TIME/4;
```


---

Додаток Г Тестбенч продовження

tb/tb_uart.vhd   Рядки 148-193

```text
148      serial_in <= '1'; wait for 2*BIT_TIME;
149      assert received = before_rx and errors = before_error
150        report "False start accepted" severity failure;
151      report "TEST false start rejected PASS";
152
153      send_rx(0, BIT_TIME, '0');
154      wait for 12*BIT_TIME; -- Hold a break after the bad stop.
155      assert errors = before_error+1 and received = before_rx
156        report "Framing error/break handling mismatch" severity failure;
157      serial_in <= '1'; wait for 2*BIT_TIME;
158      send_rx(195); expect_rx(195, before_rx);
159      report "TEST bad stop, held-low break, recovery PASS";
160
161      -- Reset aborts simultaneous active Tx/Rx without completion events.
162      before_rx := received; before_error := errors;
163      before_done := completed;
164      wait until falling_edge(clk);
165      tx_start <= '1'; tx_data <= x"A7"; serial_in <= '0';
166      wait until falling_edge(clk); tx_start <= '0';
167      wait for 3*BIT_TIME;
168      wait until falling_edge(clk); reset <= '1'; serial_in <= '1';
169      wait for 4*CLK_PERIOD;
170      assert txd = '1' and tx_busy = '0' and rx_busy = '0'
171        report "Reset did not abort frames" severity failure;
172      wait until falling_edge(clk); reset <= '0';
173      wait for 12*BIT_TIME;
174      assert received = before_rx and errors = before_error
175        and completed = before_done
176        report "Aborted frame produced an event" severity failure;
177      send_rx(231); expect_rx(231, before_rx);
178      loopback <= true; wait for 2*BIT_TIME; check_tx(90);
179      report "TEST reset during simultaneous Tx/Rx and restart PASS";
180      report "SUMMARY received=" & integer'image(received) &
181        " completed=" & integer'image(completed) &
182        " expected_errors=" & integer'image(errors);
183      report "ALL TESTS PASSED";
184      stop;
185      wait;
186    end process;
187
188    watchdog : process
189    begin
190      wait for 40 ms;
191      assert false report "Testbench timeout" severity failure;
192    end process;
193  end architecture;
```
