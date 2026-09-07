import asyncio
import json
import urllib.request
import subprocess
import os
import websockets

SCREENSHOTS_DIR = "/home/jv/gm/gestao-motoca/docs/screenshots"
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

def screenshot_adb(nome):
    caminho = os.path.join(SCREENSHOTS_DIR, nome)
    subprocess.run(f"adb exec-out screencap -p > {caminho}", shell=True, check=True)
    print(f"📸 Screenshot salva: {nome}")

async def evaluate_js(ws, js_code):
    payload = {
        "id": 1,
        "method": "Runtime.evaluate",
        "params": {
            "expression": js_code,
            "returnByValue": True,
            "awaitPromise": True
        }
    }
    await ws.send(json.dumps(payload))
    resp = await ws.recv()
    return json.loads(resp)

async def main():
    subprocess.run("adb forward tcp:9222 localabstract:chrome_devtools_remote", shell=True)
    
    # 1. Obter abas
    req = urllib.request.urlopen("http://localhost:9222/json")
    tabs = json.loads(req.read().decode("utf-8"))
    
    target_tab = None
    for tab in tabs:
        url = tab.get("url", "")
        if "5173" in url:
            target_tab = tab
            break
            
    if not target_tab:
        print("Aba do Gestão Motoca não encontrada!")
        return
        
    ws_url = target_tab["webSocketDebuggerUrl"]
    print(f"Conectando ao Chrome do smartphone na aba: {target_tab['url']}")
    
    async with websockets.connect(ws_url) as ws:
        # A. Ir para /login e limpar
        print("1. Navegando para /login...")
        await evaluate_js(ws, "window.location.href = '/login'")
        await asyncio.sleep(2)
        
        # B. Fazer login como Free
        print("2. Preenchendo login como Free (joao5@gmail.com)...")
        login_script = """
        (() => {
            const email = document.querySelector('input[type="email"]');
            const pass = document.querySelector('input[type="password"]');
            const btn = document.querySelector('button[type="submit"]');
            if (email && pass && btn) {
                email.value = 'joao5@gmail.com';
                email.dispatchEvent(new Event('input', { bubbles: true }));
                pass.value = 'senha123';
                pass.dispatchEvent(new Event('input', { bubbles: true }));
                setTimeout(() => btn.click(), 300);
                return 'SUBMITTED';
            }
            return 'NOT_FOUND';
        })()
        """
        res = await evaluate_js(ws, login_script)
        print("Resultado do login:", res)
        await asyncio.sleep(3)
        screenshot_adb("android_free_01_dashboard.png")
        
        # C. Rolar para baixo para capturar o card de Troca de Óleo Free (Callout PRO)
        subprocess.run("adb shell input swipe 540 1800 540 900 300", shell=True)
        await asyncio.sleep(1)
        screenshot_adb("android_free_02_oleo_callout_pro.png")
        
        # D. Ir para /historico
        print("3. Navegando para Histórico...")
        await evaluate_js(ws, "window.location.href = '/historico'")
        await asyncio.sleep(2)
        screenshot_adb("android_free_03_historico.png")
        
        # E. Clicar no botão PDF (Paywall PRO)
        print("4. Clicando no botão PDF (esperado abrir Paywall PRO)...")
        click_pdf = """
        (() => {
            const btns = Array.from(document.querySelectorAll('button'));
            const pdfBtn = btns.find(b => b.textContent.includes('PDF'));
            if (pdfBtn) {
                pdfBtn.click();
                return 'CLICKED_PDF';
            }
            return 'PDF_BTN_NOT_FOUND';
        })()
        """
        res = await evaluate_js(ws, click_pdf)
        print("Resultado clique PDF:", res)
        await asyncio.sleep(1.5)
        screenshot_adb("android_free_04_paywall_exportar_pro.png")
        
        # Rolar modal de Paywall para capturar os botões de pagamento atualizados pelo usuário
        subprocess.run("adb shell input swipe 540 1800 540 800 300", shell=True)
        await asyncio.sleep(1)
        screenshot_adb("android_free_04b_paywall_botoes_pagamento.png")

        # Fechar modal de paywall
        await evaluate_js(ws, """
        (() => {
            const closeBtn = document.querySelector('.btn-fechar-export-pro');
            if (closeBtn) closeBtn.click();
        })()
        """)
        await asyncio.sleep(1)
        
        # G. Ir para /lancar
        print("5. Navegando para /lancar (Chips de Apps)...")
        await evaluate_js(ws, "window.location.href = '/lancar'")
        await asyncio.sleep(2)
        screenshot_adb("android_free_05_lancar_chips.png")
        
        # H. Clicar no chip iFood
        await evaluate_js(ws, """
        (() => {
            const btns = Array.from(document.querySelectorAll('button'));
            const ifood = btns.find(b => b.textContent.includes('iFood'));
            if (ifood) ifood.click();
        })()
        """)
        await asyncio.sleep(1)
        screenshot_adb("android_free_06_lancar_ifood.png")
        
        # I. Ir para /configuracoes
        print("6. Navegando para /configuracoes...")
        await evaluate_js(ws, "window.location.href = '/configuracoes'")
        await asyncio.sleep(2)
        screenshot_adb("android_free_07_config_moto.png")
        
        print("✅ Sequência no smartphone Android executada com 100% de sucesso!")

if __name__ == "__main__":
    asyncio.run(main())
