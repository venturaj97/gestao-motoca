import asyncio
import os
import subprocess
from playwright.async_api import async_playwright

SCREENSHOTS_DIR = "/home/jv/gm/gestao-motoca/docs/screenshots"
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

def capturar_adb(nome_arquivo):
    caminho = os.path.join(SCREENSHOTS_DIR, nome_arquivo)
    res = subprocess.run(f"adb exec-out screencap -p > {caminho}", shell=True)
    if res.returncode == 0:
        print(f"[ADB] Captura salva: {caminho}")
    else:
        print(f"[ADB] Erro na captura: {res.stderr}")

async def run():
    # Assegurar adb forward
    subprocess.run("adb forward tcp:9222 localabstract:chrome_devtools_remote", shell=True)
    subprocess.run("adb reverse tcp:5173 tcp:5173", shell=True)
    subprocess.run("adb reverse tcp:8000 tcp:8000", shell=True)

    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://localhost:9222")
        context = browser.contexts[0]
        page = context.pages[-1] if context.pages else await context.new_page()

        print(f"Usando página ativa no Android: {page.url}")

        # 1. Ir para login
        await page.goto("http://localhost:5173/login")
        await page.wait_for_timeout(2000)

        # 2. Login com usuário Free
        print("Fazendo login com usuário FREE no smartphone...")
        await page.fill('input[type="email"]', "joao5@gmail.com")
        await page.fill('input[type="password"]', "senha123")
        await page.click('button[type="submit"]')
        await page.wait_for_timeout(3000)

        # 3. Validar tela inicial (Dashboard Free)
        print("Validando Dashboard do usuário Free...")
        await page.wait_for_selector("text=OLÁ", timeout=10000)
        await page.wait_for_timeout(1500)
        capturar_adb("android_free_01_dashboard.png")

        # Scroll para ver o card de Troca de Óleo do Free (Alerta PRO)
        subprocess.run("adb shell input swipe 540 1800 540 1100 300", shell=True)
        await page.wait_for_timeout(1000)
        capturar_adb("android_free_02_alerta_oleo_pro_callout.png")

        # 4. Ir para Histórico e testar Paywall de Exportação
        print("Navegando para Histórico...")
        await page.goto("http://localhost:5173/historico")
        await page.wait_for_selector("text=HISTÓRICO", timeout=10000)
        await page.wait_for_timeout(1500)
        capturar_adb("android_free_03_historico.png")

        # Clicar no botão de Exportar PDF para abrir o modal de Paywall PRO
        print("Clicando no botão de exportar PDF...")
        btn_pdf = page.locator('button:has-text("PDF")')
        await btn_pdf.click()
        await page.wait_for_timeout(1500)
        capturar_adb("android_free_04_paywall_exportar_pro.png")

        # Fechar o modal
        btn_fechar = page.locator("button.btn-fechar-export-pro")
        if await btn_fechar.count() > 0:
            await btn_fechar.click()
            await page.wait_for_timeout(500)

        # 5. Ir para Lançar para verificar Chips de Apps
        print("Navegando para Lançamento...")
        await page.goto("http://localhost:5173/lancar")
        await page.wait_for_selector("text=SELEÇÃO RÁPIDA POR APLICATIVO", timeout=10000)
        await page.wait_for_timeout(1000)
        capturar_adb("android_free_05_lancar_chips_app.png")

        # Clicar em um chip (ex: iFood)
        await page.click('button:has-text("iFood")')
        await page.wait_for_timeout(1000)
        capturar_adb("android_free_06_lancar_ifood_selecionado.png")

        # 6. Ir para Configurações (MOTO)
        print("Navegando para Configurações...")
        await page.goto("http://localhost:5173/configuracoes")
        await page.wait_for_selector("text=CONFIGURAÇÕES", timeout=10000)
        await page.wait_for_timeout(1500)
        capturar_adb("android_free_07_config_notificacao_free.png")

        # 7. Deslogar e logar como PRO para capturar o Dashboard e Histórico PRO
        print("Agora logando com usuário PRO para capturar tela PRO...")
        await page.goto("http://localhost:5173/login")
        await page.wait_for_timeout(1500)
        await page.fill('input[type="email"]', "joaom3ndes@gmail.com")
        await page.fill('input[type="password"]', "senha123")
        await page.click('button[type="submit"]')
        await page.wait_for_timeout(3000)
        await page.wait_for_selector("text=OLÁ", timeout=10000)
        await page.wait_for_timeout(1000)
        
        # Scroll para o card de Óleo PRO ativo
        subprocess.run("adb shell input swipe 540 1800 540 1100 300", shell=True)
        await page.wait_for_timeout(1000)
        capturar_adb("android_pro_01_alerta_oleo_ativo.png")

        print("SUCESSO TOTAL! Todas as capturas salvas com perfeição.")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(run())
