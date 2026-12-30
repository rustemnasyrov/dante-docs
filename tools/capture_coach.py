"""Демонстрационные снимки из собранного интерфейса Dante Coach, без Tauri и сети."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
from paths import CHROME, COACH, DATA


def capture(page, dest):
    def click(name):
        page.get_by_text(name, exact=True).first.click()

    def shot(name, selector='.app-main'):
        page.mouse.move(0, 0)
        page.wait_for_timeout(900)  # завершение анимации графиков
        page.locator(selector).first.screenshot(path=dest / (name + '.png'))

    def start_rowing():
        page.evaluate('window.live=true')
        page.wait_for_function("() => document.body.innerText.includes('Орлов Антон')")
        page.wait_for_timeout(500)
        page.evaluate('window.row()')

    page.goto('http://docs.invalid/index.html')
    click('Спортсмены')
    page.set_viewport_size({'width': 1360, 'height': 500})
    shot('athletes')
    page.set_viewport_size({'width': 1360, 'height': 1350})
    click('Динамика')
    shot('progress', '.athlete-progress')
    page.locator('.detail-close').first.click()
    page.set_viewport_size({'width': 1360, 'height': 820})
    click('Экипаж')
    start_rowing()
    shot('crew')
    click('Изменить состав')
    shot('crew_form', '.crew-form')
    page.reload()
    click('Тренер')
    start_rowing()
    page.get_by_text('DC2 ✓', exact=False).first.wait_for()
    page.screenshot(clip={'x': 0, 'y': 0, 'width': 1360, 'height': 350}, path=dest / 'coach_grid.png')
    page.evaluate('window.pending=true')
    page.get_by_text('новый вес со следующей тренировки', exact=False).first.wait_for()
    shot('pending', '.coach-tile')
    page.evaluate('window.pending=false')
    page.set_viewport_size({'width': 1360, 'height': 1180})
    click('Тренажёры')
    page.locator('.device-item').first.wait_for()
    page.wait_for_timeout(500)
    page.screenshot(clip={'x': 0, 'y': 0, 'width': 1360, 'height': 818}, path=dest / 'main_devices.png')
    page.set_viewport_size({'width': 1450, 'height': 820})
    page.reload()
    click('Журнал')
    shot('journal')
    page.locator('tr.clickable').first.click()
    block = page.locator('.rv-section').filter(has_text='Личный эталон из')
    block.locator('input').first.fill('31')
    block.locator('input').nth(1).fill('40')
    block.screenshot(path=dest / 'save_ref.png')
    page.locator('.rv-section').filter(has_text='Карта утомления').get_by_text('мощность, Вт', exact=True).click()
    shot('power_map', '.rv-section:has-text("Карта мощности по длине гребка")')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dist', type=Path, help='Каталог dist после сборки Vite')
    root = parser.parse_args().dist.resolve()

    def local(route):
        url = urlparse(route.request.url)
        path = (root / url.path.lstrip('/')).resolve()
        if url.netloc == 'docs.invalid' and path.is_relative_to(root) and path.is_file():
            route.fulfill(path=path)
        else:
            route.abort()

    with TemporaryDirectory() as td, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=CHROME)
        page = browser.new_page(viewport={'width': 1360, 'height': 940}, locale='ru-RU',
                                timezone_id='Europe/Moscow', service_workers='block', offline=True)
        page.set_default_timeout(6000)
        page.route('**/*', local)
        page.add_init_script(path=COACH / 'demo.js')
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        capture(page, Path(td))
        browser.close()
        if errors:
            raise RuntimeError(errors)
        out = DATA / 'dante-coach' / 'screenshots'
        out.mkdir(parents=True, exist_ok=True)
        for img in Path(td).glob('*.png'):
            (out / img.name).write_bytes(img.read_bytes())
            print(img.name)


if __name__ == '__main__':
    main()
