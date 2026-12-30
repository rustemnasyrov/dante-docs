"""Снимки DC2 из двух автономных имитаторов. Требуются Chrome, Playwright и Pillow."""
import argparse
import base64
import hashlib
import html
import re
from pathlib import Path
from io import BytesIO
from PIL import Image
from playwright.sync_api import sync_playwright
from paths import CHROME, DC2, DIST, ROOT, SCREENS, TEMPLATES

PANELS = [('vertical', 'dv', (600, 1024)), ('horizontal', 'dc', (1024, 600))]


def snapshot(page, prefix, size):
    page.evaluate('() => new Promise(ok => requestAnimationFrame(() => requestAnimationFrame(() => ok(true))))')
    raw = page.locator(f'#{prefix}-screen').evaluate("c => c.toDataURL('image/png').split(',')[1]")
    buf = base64.b64decode(raw)
    im = Image.open(BytesIO(buf))
    if im.size != size:
        raise ValueError(f'Пустая матрица или неверный размер {im.size}')
    return buf


def capture(browser, root, direction, prefix, size):
    panel = root / direction
    url = panel / 'index.html'
    version = (panel / 'release/VERSION').read_text().strip()
    digest = hashlib.sha256(url.read_bytes()).hexdigest()
    dest = SCREENS / direction
    dest.mkdir(parents=True, exist_ok=True)
    page = browser.new_page(viewport={'width': 1440, 'height': 1400}, offline=True)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(url.as_uri())
    page.set_default_timeout(5000)
    menu = page.locator(f'#{prefix}-page')
    page.wait_for_function("""sel => {
        const c = document.querySelector(sel);
        return c && c.getContext('2d').getImageData(0,0,c.width,c.height).data.some(v=>v>0)
    }""", arg=f'#{prefix}-screen')
    options = menu.locator('option').evaluate_all('xs=>xs.map(o=>[o.value,o.textContent])')
    titles = {int(i): re.sub(r'^\s*\d+\s*[·:—.\-]?\s*', '', name) for i, name in options}
    if len(titles) != len(options) or 1 not in titles:
        raise ValueError('Проверьте список страниц DGUS')
    rows = [f'## DC2-{direction[0].upper()} · {version} · {size[0]} × {size[1]} · {len(titles)} экранов',
            '', f'SHA-256 имитатора `{digest}`', '',
            '| ID | Страница | Базовый вид | Вариант имитатора |', '|---|---|---|---|']
    images = {}
    for trial in [False, True]:
        menu.select_option('1')
        if prefix == 'dv':
            page.locator('#dv-original').set_checked(not trial)
        else:
            page.locator('#dc-after' if trial else '#dc-before').click()
        for i in sorted(titles):
            menu.select_option(str(i))
            img = snapshot(page, prefix, size)
            # Страница 80 у DC2-H — одноцветная служебная матрица шрифтов.
            if i != 80 and Image.open(BytesIO(img)).convert("RGB").getcolors(2):
                raise ValueError(f'Нет изображения на странице {i}')
            if menu.input_value() != str(i) or errors:
                raise RuntimeError((i, errors))
            if not trial or images[i, False] != img:
                images[i, trial] = img
    for i, title in sorted(titles.items()):
        links = []
        for trial in [False, True]:
            target = dest / (f'{i:02}' + ('-preview' if trial else '') + '.png')
            if (i, trial) in images:
                target.write_bytes(images[i, trial])
                links.append(f'[{"С правками" if trial else "Снимок"}](../../{target.relative_to(ROOT)})')
            else:
                links.append('—')
        rows.append(f'| {i} | {title} | {" | ".join(links)} |')
    # Состояния журнала получаем настоящими нажатиями в координатах матрицы.
    menu.select_option('14')
    canvas = page.locator(f'#{prefix}-screen')
    box = canvas.bounding_box()
    coords = [(530, 100), (44, 170)] if prefix == 'dv' else [(376, 91), (466, 91)]
    rows += ['', '### Журнал · ' + ('DC2-V' if prefix == 'dv' else 'DC2-H'), '']
    last = snapshot(page, prefix, size)
    for (x, y), name, label in zip(coords, ['all', 'calendar'], ['Все спортсмены', 'Календарь']):
        canvas.click(position={'x': x * box['width'] / size[0], 'y': y * box['height'] / size[1]})
        img = snapshot(page, prefix, size)
        if menu.input_value() != '14' or img == last:
            raise RuntimeError(f'Проверьте кнопку {label} в {direction}')
        last = img
        target = dest / f'14-{name}.png'
        target.write_bytes(img)
        rows.append(f'- [{label}](../../{target.relative_to(ROOT)})')
    count = len(images) + 2
    if prefix == 'dv':
        rows += ['', '### Состояния тренировки и заезда · DC2-V', '']
        for number, phase, label in [(12, 'rest', 'Отдых'), (12, 'finish', 'Финиш'),
                                     (17, 'count', 'Обратный отсчёт'), (17, 'finish', 'Финиш заезда')]:
            menu.select_option(str(number))
            page.locator('#dv-phase').select_option(phase)
            target = dest / f'{number}-{phase}.png'
            target.write_bytes(snapshot(page, prefix, size))
            rows.append(f'- [{label}](../../{target.relative_to(ROOT)})')
            count += 1
    if errors:
        raise RuntimeError(errors)
    page.close()
    print(direction, len(titles), 'страниц,', count, 'снимков')
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dwin', nargs='?', type=Path, default=ROOT.parent / 'dc2-dwin')
    args = parser.parse_args()
    lines = ['# Экраны дисплеев DC2', '',
             'Снимки получены из автономных имитаторов. Номер — ID страницы DGUS. '
             'Значения, имена, QR и версии на экранах демонстрационные.', '',
             'Для DC2-V включено «До изменений», для DC2-H выбран вариант «На стенде». '
             'Эти режимы служат для сравнения и не подтверждают поведение конкретной платы. '
             'В последней колонке показаны только визуально отличающиеся варианты. '
             'Для DC2-V 0.6.26 новое меню и журнал находятся именно в этой колонке. Дополнительные варианты нужно сверять с конкретной прошивкой.', '']
    practice = (TEMPLATES / 'practice.html').read_text()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=CHROME)
        for settings in PANELS:
            lines += capture(browser, args.dwin.resolve(), *settings) + ['']
            folder = settings[0]
            panel = (args.dwin / folder / 'index.html').read_text()
            panel = re.sub(r'<footer.*?</footer>', '', panel, flags=re.S)
            panel = panel.replace('</head>', '<style>header,#dv-mark,#dc-mark{display:none!important}body{padding:8px}</style></head>')
            if folder == 'horizontal':
                panel = panel.replace('</body>', '<script>document.getElementById("dc-menu").click()</script></body>')
            practice = practice.replace('__' + folder.upper() + '__', html.escape(panel, quote=True))
        browser.close()
    DIST.mkdir(exist_ok=True)
    (DIST / 'Практикум_DC2.html').write_text(practice)
    (DC2 / 'screens.md').write_text('\n'.join(lines))


if __name__ == '__main__':
    main()
