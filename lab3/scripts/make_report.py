"""Create the report only from completed and verified laboratory results."""
from pathlib import Path
from xml.sax.saxutils import escape
import json, textwrap
from PIL import Image as PILImage
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Table,
    TableStyle, Spacer, PageBreak, Image, Preformatted, KeepTogether)

ROOT=Path(__file__).resolve().parents[1]
S=json.loads((ROOT/'results/summary.json').read_text(encoding='utf-8'))
assert S['simulation_passed'] and S['loopback_values']==256
assert S['received']==263 and S['expected_errors']==1
FMAX=next(iter(S['fmax'].values()))['achieved']
assert FMAX>=12
OUT=ROOT/'output/pdf/Звіт_ЛР3_КІ409_Ільєв_ІР_варіант7.pdf'
OUT.parent.mkdir(parents=True,exist_ok=True)
FONT=Path('C:/Windows/Fonts')
for n,f in [('TimesUA','times.ttf'),('TimesUA-Bold','timesbd.ttf'),
    ('TimesUA-Italic','timesi.ttf'),('CodeUA','consola.ttf')]:
    pdfmetrics.registerFont(TTFont(n,str(FONT/f)))
pdfmetrics.registerFontFamily('TimesUA',normal='TimesUA',bold='TimesUA-Bold',
    italic='TimesUA-Italic',boldItalic='TimesUA-Bold')
body=ParagraphStyle('Body',fontName='TimesUA',fontSize=11.5,leading=15.5,
    alignment=TA_JUSTIFY,spaceAfter=8)
center=ParagraphStyle('Center',parent=body,alignment=TA_CENTER)
heading=ParagraphStyle('Heading',parent=center,fontName='TimesUA-Bold',
    fontSize=15,leading=20,spaceAfter=13)
sub=ParagraphStyle('Sub',parent=body,fontName='TimesUA-Bold',fontSize=12.5,
    leading=17,alignment=TA_LEFT,spaceBefore=7,spaceAfter=7)
caption=ParagraphStyle('Caption',parent=center,fontName='TimesUA-Italic',
    fontSize=10.5,leading=13.5,spaceAfter=10)
cell=ParagraphStyle('Cell',parent=body,fontSize=10.2,leading=12.7,
    alignment=TA_LEFT,spaceAfter=0)
code_style=ParagraphStyle('Code',fontName='CodeUA',fontSize=9.2,leading=12,
    alignment=TA_LEFT,spaceAfter=8)
story=[]; md=[]
def p(t,style=body):
    story.append(Paragraph(escape(t).replace('\n','<br/>'),style));md.append(t+'\n')
def h(t):p(t,heading)
def sh(t):p(t,sub)
def page():story.append(PageBreak());md.append('\n---\n')
def table(rows,widths):
    data=[[Paragraph(('<b>'+escape(str(v))+'</b>') if i==0 else escape(str(v)),cell)
        for v in row] for i,row in enumerate(rows)]
    t=Table(data,colWidths=[w*mm for w in widths],repeatRows=1,hAlign='CENTER')
    t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'MIDDLE'),
        ('GRID',(0,0),(-1,-1),.4,colors.HexColor('#aaaaaa')),
        ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#eeeeee')),
        ('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),
        ('TOPPADDING',(0,0),(-1,-1),4.5),('BOTTOMPADDING',(0,0),(-1,-1),4.5)]))
    story.extend([t,Spacer(1,8)]);md.append('\n'.join('| '+' | '.join(map(str,r))+' |' for r in rows)+'\n')
def code(t):story.append(Preformatted(t,code_style));md.append('```text\n'+t+'\n```\n')
def picture(name,cap,width=170):
    path=ROOT/'images'/name; im=PILImage.open(path)
    story.append(Image(str(path),width=width*mm,height=width*mm*im.height/im.width))
    p(cap,caption);md.append(f'![{cap}](images/{name})\n')

# Cover follows the supplied course report's academic layout.
p('Міністерство освіти і науки України',center)
p('НАЦІОНАЛЬНИЙ УНІВЕРСИТЕТ\n«ЛЬВІВСЬКА ПОЛІТЕХНІКА»',
    ParagraphStyle('Uni',parent=center,fontName='TimesUA-Bold',fontSize=14,leading=20))
p('Кафедра СКС',center)
story.append(Spacer(1,38*mm))
p('ЗВІТ',ParagraphStyle('Title',parent=heading,fontSize=19,leading=25))
p('до лабораторної роботи № 3',ParagraphStyle('Num',parent=center,fontSize=16,leading=22))
p('з дисципліни\n«Автоматизоване проєктування комп’ютерних систем»',center)
p('Розробка та верифікація послідовних\nкомунікаційних протоколів на ПЛІС',
    ParagraphStyle('Theme',parent=heading,fontSize=16,leading=21,spaceBefore=13))
p('Варіант 7\nUART мовою VHDL',center)
story.append(Spacer(1,23*mm))
t=Table([['','Виконав'],['','студент групи КІ 409'],['','Ільєв І. Р.']],[90*mm,80*mm])
t.setStyle(TableStyle([('FONTNAME',(0,0),(-1,-1),'TimesUA'),
    ('FONTSIZE',(0,0),(-1,-1),13),('BOTTOMPADDING',(0,0),(-1,-1),7)]))
story.append(t);story.append(Spacer(1,28*mm));p('Львів 2026',center)
page()

h('1 Мета роботи та індивідуальне завдання')
p('Мета роботи - набути навичок проєктування UART на ПЛІС, опису апаратури мовою VHDL, функціональної верифікації та аналізу ресурсів і часових характеристик після синтезу.')
p('За номером 7 у списку я обрав варіант 7: протокол UART, мова VHDL. Спочатку я реалізував та перевірив апаратну модель, виконав синтез і трасування, після чого створив цей звіт. Усі наведені результати отримані з журналів фактичних запусків.')
table([['Параметр','Прийняте значення'],['Формат кадру','8N1: 8 бітів, без парності, 1 стоп-біт'],
    ['Порядок передавання','LSB first, молодший біт першим'],['Системний clock','12 МГц, період 83,333333 нс'],
    ['Задана швидкість','115200 бод'],['Мова опису','VHDL-2008'],
    ['Ціль синтезу','Lattice iCE40 HX8K, корпус CT256']], [57,113])
p('Конкретної моделі ПЛІС або плати у завданні не визначено. Для відтворюваного аналізу я використав iCE40 HX8K. Призначення ніжок автоматичне; фізичне завантаження на плату не проводив.')
sh('Розрахунок дільника та швидкості')
code('N = round(12 000 000 / 115 200) = 104\nB_actual = 12 000 000 / 104 = 115 384,615 бод\nError = (B_actual / 115 200 - 1) * 100% = +0,16026%\nT_bit = 104 / 12 МГц = 8,666667 мкс\nT_frame = 10 * T_bit = 86,666667 мкс')
p('UART не передає окремий тактовий сигнал. У стані спокою лінія має рівень 1; стартовий біт - 0, після нього передаються вісім бітів даних і стоп-біт 1. Дільник реалізований лічильником системних тактів, тому окремого внутрішнього clock немає.')
page()

h('2 Архітектура та діаграми станів')
p('Я розділив модуль на uart_tx, uart_rx та uart_top, який з’єднує паралельні й послідовні порти. Tx і Rx працюють незалежно, тому інтерфейс підтримує одночасне передавання та приймання. Усі регістри використовують один системний clk.')
picture('fsm_tx.png','Рисунок 1 - FSM передавача UART',160)
p('У стані IDLE передавач приймає start і фіксує data_in. Стартовий, кожний інформаційний та стоповий біти утримуються рівно 104 такти. Після повного стоп-біта формується done тривалістю один такт; запити під час busy ігноруються.')
picture('fsm_rx.png','Рисунок 2 - FSM приймача UART',160)
p('Асинхронний rxd проходить через rx_meta та rx_sync. Приймач перевіряє старт через половину біта, а дані й стоп - через повні бітові інтервали. Низький стоп формує frame_error без valid. Стан RECOVER очікує повернення лінії до 1, щоб тривалий break не створював повторних кадрів.')
page()

h('3 Інтерфейс та функціональна верифікація')
table([['Сигнали','Призначення та умова використання'],
    ['clk, reset','Один системний clock; reset синхронний, активний 1.'],
    ['tx_start, tx_data','Однотактовий start приймається за tx_busy=0. Байт фіксується.'],
    ['txd, tx_busy, tx_done','Послідовний вихід, ознака зайнятості та однотактове завершення.'],
    ['rxd, rx_data','Асинхронний вхід і останній коректно прийнятий байт.'],
    ['rx_valid, rx_error','Взаємовиключні однотактові імпульси результату.'],
    ['rx_busy','Приймач перевіряє або приймає кадр, чи очікує завершення break.']], [51,119])
p('Тестбенч формує clk і reset, перевіряє вихід Tx незалежним побітовим декодером та подає кадри на Rx від окремого джерела. У loopback я перевірив усі 256 значень байта. Для зовнішнього джерела задав фазовий зсув відносно clk та змінював тривалість біта.')
table([['Перевірка','Фактичний результат'],['Reset та idle','PASS, txd=1, Tx/Rx не зайняті'],
    ['Усі байти 00-FF','256/256 PASS, дані й порядок бітів правильні'],
    ['Тривалість кадру Tx','Рівно 10×104 системних тактів'],
    ['Запит під час busy','Проігнорований, зафіксований байт не змінено'],
    ['Незалежний Rx','96 і 3C прийняті без додаткової паузи між кадрами'],
    ['Період біта 98% і 102%','55 і AA прийняті, PASS'],
    ['Хибний старт','Імпульс 1/4 біта відкинутий без подій'],
    ['Поганий стоп та break','Одна очікувана помилка, потім C3 прийнятий'],
    ['Reset під час Tx/Rx','Переривання без подій; E7 і Tx 5A після reset - PASS']], [62,108])
code('SUMMARY received=263 completed=257 expected_errors=1\nALL TESTS PASSED\nsimulation stopped @23348291853453fs')
p('Підсумок: 263 коректно прийняті кадри, 257 завершених передач і одна навмисно створена помилка. Модельований час - 23,348292 мс. Монітор також перевіряє однотактовість valid, error і done та забороняє одночасні valid і error.')
page()

h('4 Осцилограми симуляції')
p('Нижче наведені знімки GTKWave із фактичного VCD симуляції. Для читабельності я обрізав порожні частини вікон; повні оригінали збережено в images. Скорочені VCD містять незмінені значення сигналів із вибраних інтервалів; час у кожному вікні починається з нуля.')
picture('gtkwave_loopback.png','Рисунок 3 - GTKWave, передавання A5 та приймання A5 у loopback')
p('На рисунку 3 кадр починається приблизно на 2 мкс. Для A5 послідовність даних LSB first: 1, 0, 1, 0, 0, 1, 0, 1. Приймач оновлює rx_data з A4 до A5 і формує rx_valid; передавач завершує повний кадр через 86,667 мкс. Повторний start під час busy не перезапускає передавання.')
picture('gtkwave_rx.png','Рисунок 4 - GTKWave, незалежне джерело передає 96 і 3C')
p('На рисунку 4 два сусідні кадри прийнято як 96 та 3C. Rx не використовує внутрішній таймер передавача, тому цей тест перевіряє незалежну роботу приймання. Джерело починає кадри між фронтами системного clock.')
picture('vcd_clock.png','Рисунок 5 - Графік із VCD, десять періодів clk на початку старт-біта',160)
p('Збільшений фрагмент показує період clk 83,333334 нс у тестбенчі. Під час стартового біта txd=0, tx_busy=1. Невелике округлення періоду на рівні фемтосекунд потрібне лише для дискретної шкали часу симулятора.')
page()

h('5 Помилки кадру та відновлення')
picture('vcd_error.png','Рисунок 6 - Графік із VCD, помилковий стоп-біт і відновлення приймання',150)
p('На рисунку 6 після хибного старту я подав байт 00 з низьким стоп-бітом і продовжив утримувати лінію у 0. Близько 90 мкс формується rx_error; rx_valid залишається 0, а rx_data зберігає попереднє значення AA. Під час подальшого break повторних помилок і байтів немає.')
p('Після повернення rxd до 1 приймач переходить із RECOVER до IDLE. Наступний коректний кадр C3 оновлює rx_data та формує rx_valid приблизно на 298 мкс. Права межа рисунка також містить початок наступного тесту скидання.')
sh('Перевірка розбіжності швидкостей')
p('Для окремих кадрів я задав T_bit=0,98×T_nominal і T_bit=1,02×T_nominal. Це відповідає швидкостям приблизно +2,041% та -1,961% від локальної швидкості UART. Тестові байти 55 і AA прийнято правильно. Цей результат підтверджує саме випробувані режими, а не довільну допустиму похибку для всіх умов.')
sh('Скидання під час одночасного обміну')
p('Тест запускає Tx і приймання зовнішнього кадру, потім активує reset через три біти. Після скидання txd повертається до 1, обидва busy скидаються. Незавершені кадри не формують done, valid або error. Після відновлення окремо перевірено приймання E7 і loopback передавання 5A.')
sh('Відтворюваність осцилограм')
table([['Вікно','Час у повному VCD, мкс'],['loopback_a5','14395,291782 - 14487,291782'],
    ['independent_rx','22352,308846 - 22534,308846'],
    ['framing_recovery','22723,208516 - 23033,208516']], [65,105])
p('Повний VCD створює GHDL; скрипт figures.py лише вибирає інтервали та переносить їх початок у нуль. Числові часові межі збережено в results/windows/windows.json. Журнал results/simulation.log містить результати кожної автоматичної перевірки.')
page()

h('6 Синтез та використання ресурсів')
p('Я виконав послідовність GHDL synth → технологічне відображення Yosys synth_ice40 → розміщення та трасування nextpnr-ice40. Verilog-файл у цьому потоці є автоматично отриманим нетлістом із мого VHDL-коду, а не окремою реалізацією UART. Після синтезу перевірка check -assert завершилася успішно.')
table([['Елемент після синтезу','Кількість'],['SB_LUT4','97'],['SB_DFFESR','42'],
    ['SB_DFFSR','12'],['Усього тригерів','54'],['SB_CARRY','12']], [117,53])
table([['Ресурс після трасування','Використано','Доступно','Частка'],
    ['Логічні комірки LC','130','7680','1,69%'],['Блоки RAM','0','32','0%'],
    ['PLL','0','2','0%'],['Глобальні буфери SB_GB','2','8','25%'],
    ['Порти SB_IO','26','206','12,62%']], [75,32,32,31])
p('LUT і тригери можуть спільно використовувати одну логічну комірку, тому їх не слід просто додавати для оцінки LC. nextpnr також використовує комірки для узгодження ланцюгів перенесення. Один глобальний буфер обслуговує clk, другий - мережу reset.')
sh('Аналіз часових характеристик')
table([['Показник','Значення після трасування'],['Ціль та seed','HX8K CT256, seed=7'],
    ['Задана частота','12,00 МГц, період 83,333 нс'],
    ['Fmax внутрішнього clock',f'{FMAX:.5f} МГц'],
    ['Критичний період',f'{1000/FMAX:.6f} нс'],
    ['Критичний шлях','rx.count[3] → логіка enable → rx.count'],
    ['Складові затримки','2,23 нс логіки + 4,19 нс трасування'],
    ['Запас періоду при 12 МГц',f'{1000/12-1000/FMAX:.3f} нс'],
    ['Перевірка обмеження','PASS at 12.00 MHz']], [72,98])
code("Max frequency for clock 'clk$SB_IO_IN_$glb_clk':\n155.86 MHz (PASS at 12.00 MHz)\n1 warning, 0 errors\nProgram finished normally.")
page()

h('7 Оцінка результатів та порядок запуску')
p(f'Отримане Fmax перевищує потрібні 12 МГц у {FMAX/12:.2f} раза. Отже, внутрішні синхронні шляхи задовольняють вибране тактування, а дільник 104 формує потрібну швидкість UART з похибкою +0,16026%. Fmax не є безпосередньо швидкістю UART: при зміні clk потрібно перерахувати дільник та повторити перевірку.')
p('Часовий результат стосується конкретного кристала, seed і отриманого розміщення. Через відсутність заданої плати я не визначав її затримки вводу/виводу та не робив прив’язки ніжок. Це аналіз реалізованої логіки, а не підтвердження timing зовнішніх з’єднань або роботи на фізичному обладнанні.')
p('У журналі nextpnr одне попередження: PCF не заданий, тому ніжки обрано автоматично. GHDL попереджає, що атрибут ASYNC_REG не обробляється. Два каскади rx_meta/rx_sync залишаються у моделі й нетлісті, але використаний потік не гарантує їх спеціального фізичного розміщення; оцінювання MTBF не проводив.')
sh('Відтворення результату')
p('Потрібні GHDL 6.0.0, Python 3.10+, Yosys і nextpnr-ice40. Використаний пакет OSS CAD Suite має дату 2026-10-21. Точні версії, команди, SHA256 завантажень та інструкції є в README.md і results/versions.json. З каталогу lab3:')
code('python scripts/run.py --synth\n# Windows із локальними інструментами:\npython scripts/run.py --tools D:/Code/labs/.lab3-tools --synth')
p('Симулятор формує results/uart.vcd і simulation.log. Скрипт завершується з помилкою при провалі assertion або timing. Для перегляду я відкривав VCD у GTKWave. Паралельний споживач має зчитувати rx_data в такт rx_valid: буфер FIFO не реалізований.')
sh('Висновок')
p('Я розробив UART 8N1 мовою VHDL для варіанта 7, окремо реалізував передавач і приймач та перевірив їх автоматичним тестбенчем. Усі 256 значень байта передаються і приймаються правильно; обробка хибного старту, неправильного стоп-біта, break і reset відповідає прийнятій архітектурі. Синтезований проєкт використовує 97 LUT і 54 тригери, після трасування займає 130 LC. Fmax 155,86 МГц забезпечує роботу від системного clock 12 МГц.')
p('Практичні файли збережено в гілці feature/develop/3-uart-vhdl репозиторію 409CSAD7. У методичці для task3.pdf назва PR задана як lab2/testbench; її збережено буквально. Схвалення викладача, злиття в develop і захист лабораторної не входять до результатів наведених локальних запусків.')
sh('Використані джерела')
for t in ['1. task3.pdf. Методичні вказівки до лабораторної роботи III, стор. 1-4.',
    '2. GHDL. Synthesis: https://ghdl.github.io/ghdl/using/Synthesis.html',
    '3. OSS CAD Suite: https://github.com/YosysHQ/oss-cad-suite-build',
    '4. Власні результати: simulation.log, yosys.log, nextpnr.log, timing.json.']:p(t)

# Full exact listings, with line numbers and deterministic page splits.
for title,rel in [('А Передавач UART','rtl/uart_tx.vhd'),
    ('Б Приймач UART','rtl/uart_rx.vhd'),('В Верхній рівень','rtl/uart_top.vhd'),
    ('Г Тестбенч','tb/tb_uart.vhd')]:
    lines=(ROOT/rel).read_text(encoding='utf-8').splitlines()
    # 49 lines at 12pt fit A4; final testbench page has no orphan line.
    for offset in range(0,len(lines),49):
        page();h('Додаток '+title+(' продовження' if offset else ''))
        p(rel+'   Рядки '+str(offset+1)+'-'+str(min(offset+49,len(lines))),caption)
        chunk=lines[offset:offset+49]
        assert max(map(len,chunk),default=0)<=86, 'Code exceeds page width'
        code('\n'.join(f'{i+offset+1:3}  {line}' for i,line in enumerate(chunk)))
def footer(canvas,doc):
    if doc.page>1:
        canvas.saveState();canvas.setFont('TimesUA',10)
        canvas.drawString(20*mm,13*mm,'Ільєв І. Р.   КІ 409   ЛР 3   Варіант 7')
        canvas.drawRightString(190*mm,13*mm,str(doc.page));canvas.restoreState()
doc=SimpleDocTemplate(str(OUT),pagesize=A4,rightMargin=20*mm,leftMargin=20*mm,
    topMargin=17*mm,bottomMargin=21*mm,title='Лабораторна робота 3 UART VHDL Варіант 7',
    author='Ільєв І. Р., КІ 409')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
(ROOT/'report_source.md').write_text('\n'.join(line.rstrip() for line in '\n'.join(md).splitlines())+'\n',encoding='utf-8')
print(OUT)
