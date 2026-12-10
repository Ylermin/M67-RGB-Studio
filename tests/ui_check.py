"""Real frontend + real offline backend in Edge. No simulated HID connection.
Run manually: python tests/ui_check.py [--screenshots]
"""
import json
from pathlib import Path
import sys
import tempfile
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from playwright.sync_api import sync_playwright
from backend.controller import Controller
from backend.bridge import Bridge

ROOT = Path(__file__).resolve().parents[1]


def run():
    with tempfile.TemporaryDirectory() as temp:
        c = Controller(ROOT / 'resources', Path(temp), offline=True)
        bridge = Bridge(c)
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(channel='msedge', headless=True)
                page = browser.new_page(viewport=dict(width=1440, height=920), device_scale_factor=1, locale='fr-FR')
                errors = []
                page.on('pageerror', lambda e: errors.append(str(e)))
                page.expose_function('_bootstrap', bridge.bootstrap)
                page.expose_function('_state', bridge.state)
                page.expose_function('_action', bridge.action)
                page.expose_function('_tray_status', bridge.tray_status)
                page.expose_function('_startup_status', bridge.startup_status)
                page.expose_function('_set_locale', bridge.set_locale)
                page.add_init_script('window.pywebview={api:{bootstrap:()=>window._bootstrap(),state:()=>window._state(),action:(n,d)=>window._action(n,d),tray_status:()=>window._tray_status(),startup_status:()=>window._startup_status(),set_locale:(code)=>window._set_locale(code)}}')
                page.goto((ROOT / 'frontend' / 'index.html').as_uri())
                page.wait_for_function('window.studioReady === true')
                # The startup overlay intercepts pointer input until it closes.
                page.locator('#intro').wait_for(state='hidden', timeout=10000)
                assert page.locator('.key').count() == 67
                assert page.locator('.extra-led').count() == 10
                assert page.locator('#connection').inner_text() == 'Mode aperçu · clavier hors ligne'
                # Simulate firmware metadata only; no HID writes or actual flash.
                update_checks = page.evaluate("""() => {
                    const old = [firmwareBundle, firmwareV4Bundle, remoteFirmware, deferredFirmware];
                    const mock = v => ({connected:true, firmware:v, firmware_status:'verified'});
                    const visible = id => !document.getElementById(id).classList.contains('hidden');
                    try {
                        firmwareBundle=true; firmwareV4Bundle=true; remoteFirmware=0;
                        deferredFirmware=null;
                        updateFirmwareNotice(mock(2));
                        const v2Offer=visible('firmware-notice') && visible('firmware-install')
                            && document.getElementById('firmware-install').textContent.includes('V4');
                        document.getElementById('firmware-install').click();
                        const wizard=visible('firmware-guide') && document.getElementById('fw-version').value==='4'
                            && document.getElementById('fw-write').disabled;
                        document.getElementById('fw-cancel').click();
                        deferredFirmware=updateKey(mock(2));
                        updateFirmwareNotice(mock(2));
                        const deferred=!visible('firmware-notice');
                        deferredFirmware=null;
                        updateFirmwareNotice(mock(4));
                        const current=!visible('firmware-notice');
                        firmwareV4Bundle=false;
                        remoteFirmware=4;
                        updateFirmwareNotice(mock(2));
                        const remote=visible('firmware-notice') && visible('firmware-release')
                            && !visible('firmware-install');
                        remoteFirmware=0;
                        updateFirmwareNotice(mock(2));
                        const missing=!visible('firmware-notice');
                        return {v2Offer,wizard,deferred,current,remote,missing};
                    } finally {
                        [firmwareBundle,firmwareV4Bundle,remoteFirmware,deferredFirmware]=old;
                        firmwareWizard=false;
                        document.getElementById('firmware-guide').classList.add('hidden');
                        updateFirmwareNotice(state.device);
                    }
                }""")
                assert all(update_checks.values()), update_checks
                box0 = page.locator('#key-0').bounding_box()
                box2 = page.locator('#key-2').bounding_box()
                page.mouse.move(box0['x'] - 3, box0['y'] - 3)
                page.mouse.down()
                page.mouse.move(box2['x'] + box2['width'] + 2, box2['y'] + box2['height'] + 2, steps=8)
                page.mouse.up()
                assert page.locator('#selection-count').inner_text() == '3'
                page.locator('#key-29').click()
                page.locator('#key-33').click(modifiers=['Control'])
                page.locator('#key-34').click(modifiers=['Control'])
                page.locator('#key-35').click(modifiers=['Control'])
                assert page.locator('#selection-count').inner_text() == '4'
                if '--screenshots' in sys.argv:
                    (ROOT / 'docs' / 'screenshots').mkdir(exist_ok=True)
                    page.screenshot(path=str(ROOT / 'docs/screenshots/editor.png'), full_page=True)
                before = page.evaluate('window.studioProfileForClose().colors[29]')
                page.locator('#fill').click()
                assert page.evaluate('window.studioProfileForClose().colors[29]') == [178, 255, 119]
                page.locator('#undo').click()
                assert page.evaluate('window.studioProfileForClose().colors[29]') == before
                page.locator('#redo').click()
                assert page.evaluate('window.studioProfileForClose().colors[29]') == [178, 255, 119]
                page.locator('[data-tool="picker"]').click()
                page.locator('#key-0').click()
                assert page.locator('#hex').input_value() == '#413569'
                page.locator('#hex').fill('#ff0000')
                page.locator('#hex').press('Tab')
                page.locator('[data-tool="brush"]').click()
                page.locator('#key-1').click()
                assert page.evaluate('window.studioProfileForClose().colors[1]') == [255, 0, 0]
                page.locator('[data-tool="select"]').click()
                page.locator('#select-extras').click()
                assert page.locator('#selection-count').inner_text() == '10'
                page.locator('#fill').click()
                assert page.evaluate('window.studioProfileForClose().colors[13]') == [255, 0, 0]
                page.locator('.nav[data-view="animations"]').click()
                page.locator('#add-frame').click()
                page.locator('#frame-time').fill('2')
                page.locator('#add-frame').click()
                assert page.locator('.frame').count() == 2
                page.locator('[data-effect="horizontal"]').click()
                page.locator('#play').click()
                page.wait_for_function('document.querySelector("#play").textContent === "Arrêter"')
                page.wait_for_timeout(300)
                assert c.playing
                if '--screenshots' in sys.argv:
                    page.screenshot(path=str(ROOT / 'docs/screenshots/animations.png'), full_page=True)
                page.locator('#play').click()
                page.locator('.nav[data-view="profiles"]').click()
                page.locator('#duplicate').click()
                page.wait_for_function('document.querySelectorAll(".profile-card").length===2')
                page.locator('#profile-name').fill('Night shift')
                page.locator('#profile-name').press('Tab')
                page.wait_for_timeout(700)
                assert c.profile['name'] == 'Night shift'
                page.locator('#application').fill('game.exe')
                page.locator('#application').press('Tab')
                page.wait_for_timeout(700)
                assert c.profile['application'] == 'game.exe'
                if '--screenshots' in sys.argv:
                    page.screenshot(path=str(ROOT / 'docs/screenshots/profiles.png'), full_page=True)
                page.locator('.nav[data-view="device"]').click()
                # Offline mode must prevent hardware-only actions.
                from playwright.sync_api import expect
                for control in ['diagnostic', 'read', 'native', 'visual-test', 'native-read', 'native-apply', 'sync']:
                    expect(page.locator('#' + control)).to_be_disabled()
                assert not c.device.snapshot()['connected']
                page.set_viewport_size(dict(width=1024, height=720))
                assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
                page.locator('.nav[data-view="editor"]').click()
                assert page.locator('.key').count() == 67
                if '--screenshots' in sys.argv:
                    page.screenshot(path=str(ROOT / 'docs/screenshots/compact.png'), full_page=True)
                # Verify each catalog and live language switch without changing keyboard data.
                rows = page.evaluate('window.M67_LOCALES')
                assert len(rows) >= 20
                assert len({row[0] for row in rows}) == len(rows)
                assert all(len(row) == len(rows[0]) for row in rows)
                assert page.locator('#locale-select option').count() == len(rows)
                for row in rows:
                    page.evaluate('(code)=>window.M67I18n.apply(code)', row[0])
                    assert page.locator('html').get_attribute('lang') == row[0]
                    assert row[2] in page.locator('.nav[data-view="editor"]').inner_text()
                    assert page.locator('#select-all').inner_text().strip() == row[15]
                    assert page.locator('#key-29').count() == 1
                    assert page.locator('.extra-led').count() == 10
                page.locator('#locale-select').select_option('zh-CN')
                page.wait_for_function('document.documentElement.lang === "zh-CN"')
                assert page.locator('#fw-write').inner_text() == '确认并安装'
                page.wait_for_timeout(300)
                assert bridge.locale_status() == 'zh-CN'
                page.locator('#locale-select').select_option('fr')
                page.wait_for_timeout(300)
                assert bridge.locale_status() == 'fr'
                assert not errors, errors
                browser.close()
                print('UI PASS: real offline backend; 67+10 layout, multi-select, paint, undo/redo, picker, brush, extras, timeline, animation, profiles, autosave, errors, 1024px layout. No JS errors.')
        finally:
            c.close()


if __name__ == '__main__':
    run()
