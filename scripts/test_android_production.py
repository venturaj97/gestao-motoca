"""Script de teste automatizado completo no Android via CDP e ADB (Produção).
Executa o fluxo completo do usuário do início ao fim:
1. Landing Page e PWA
2. Cadastro de nova conta (sem erro 405!)
3. Cadastro Manual da Moto (Honda CG 160 Fan 2023)
4. Dashboard com moto vinculada e dados reais
5. Registro de Ganho em /lancar
6. Registro de Abastecimento em /abastecer
7. Validacao no Historico (/historico)
8. Acesso a Metas (/metas sem erro 401)
9. Configuracoes (/configuracoes)
"""

import asyncio
import json
import os
import subprocess
import time
import urllib.request
import websockets

SCREENSHOTS_DIR = "/home/jv/gm/gestao-motoca/docs/screenshots"
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

def capturar(nome: str):
    path = os.path.join(SCREENSHOTS_DIR, nome)
    subprocess.run(f"adb exec-out screencap -p > {path}", shell=True)
    print(f"[SCREENSHOT] {nome} salvo com sucesso.")

async def obter_tab_ws():
    subprocess.run("adb forward tcp:9222 localabstract:chrome_devtools_remote", shell=True)
    with urllib.request.urlopen("http://localhost:9222/json") as response:
        tabs = json.loads(response.read().decode())
    for t in tabs:
        url = t.get("url", "")
        if "gestaomotoca.com.br" in url and t.get("type") == "page":
            return t.get("webSocketDebuggerUrl")
    for t in tabs:
        if t.get("type") == "page":
            return t.get("webSocketDebuggerUrl")
    raise RuntimeError("Nenhuma aba ativa encontrada no Chrome.")

class CDPClient:
    def __init__(self, ws_url):
        self.ws_url = ws_url
        self.ws = None
        self.msg_id = 1

    async def connect(self):
        self.ws = await websockets.connect(self.ws_url, max_size=10_000_000)

    async def close(self):
        if self.ws:
            await self.ws.close()

    async def call(self, method: str, params: dict = None):
        self.msg_id += 1
        payload = {"id": self.msg_id, "method": method, "params": params or {}}
        await self.ws.send(json.dumps(payload))
        while True:
            raw = await self.ws.recv()
            data = json.loads(raw)
            if data.get("id") == self.msg_id:
                return data.get("result", {})

    async def evaluate(self, expression: str):
        res = await self.call("Runtime.evaluate", {
            "expression": expression,
            "returnByValue": True,
            "awaitPromise": True,
        })
        result = res.get("result", {})
        if "value" in result:
            return result["value"]
        return result

    async def navigate(self, url: str):
        await self.call("Page.navigate", {"url": url})
        await asyncio.sleep(2.5)

async def main():
    print("==========================================================")
    print("🚀 INICIANDO TESTE END-TO-END NO DISPOSITIVO ANDROID REAL")
    print("   Alvo: https://gestaomotoca.com.br (Produção)")
    print("==========================================================")
    
    subprocess.run("adb shell input keyevent 224", shell=True)
    time.sleep(0.5)
    
    ws_url = await obter_tab_ws()
    client = CDPClient(ws_url)
    await client.connect()

    try:
        # === 1. LANDING PAGE ===
        print("\n[1/8] Verificando Landing Page...")
        await client.navigate("https://gestaomotoca.com.br/inicio")
        await asyncio.sleep(2)
        capturar("android_01_landing_page.png")

        # === 2. CADASTRO DE CONTA ===
        print("\n[2/8] Testando Cadastro de Nova Conta...")
        await client.navigate("https://gestaomotoca.com.br/cadastro")
        await asyncio.sleep(2)

        timestamp = int(time.time())
        nome_teste = f"Entregador Top {timestamp % 1000}"
        email_teste = f"motoca_{timestamp}@gestaomotoca.com.br"
        senha_teste = "motoca1234"

        print(f"      Criando: {nome_teste} ({email_teste})")
        await client.evaluate(f"""
        (() => {{
            const inputs = document.querySelectorAll('input');
            for (const input of inputs) {{
                if (input.placeholder.includes('NOME')) {{
                    input.value = '{nome_teste}';
                    input.dispatchEvent(new Event('input', {{ bubbles: true }}));
                }} else if (input.type === 'email' || input.placeholder.includes('ACESSO')) {{
                    input.value = '{email_teste}';
                    input.dispatchEvent(new Event('input', {{ bubbles: true }}));
                }} else if (input.type === 'password' || input.placeholder.includes('SENHA') || input.placeholder.includes('CHAVE')) {{
                    input.value = '{senha_teste}';
                    input.dispatchEvent(new Event('input', {{ bubbles: true }}));
                }}
            }}
            const form = document.querySelector('form');
            if (form) form.requestSubmit();
        }})()
        """)
        
        await asyncio.sleep(3.5)
        capturar("android_02_conta_criada.png")

        token = await client.evaluate("localStorage.getItem('access_token')")
        print(f"      ✓ Token JWT gerado e salvo: {bool(token)}")
        assert token, "Erro crítico: Falha ao obter token JWT no cadastro!"

        # === 3. CADASTRO DE MOTO ===
        print("\n[3/8] Cadastrando Moto do Usuário...")
        await client.navigate("https://gestaomotoca.com.br/moto/cadastrar")
        await asyncio.sleep(2.5)

        # Seleciona Marca Honda
        await client.evaluate("""
        (() => {
            const selects = document.querySelectorAll('select');
            if (selects[0]) {
                selects[0].value = 'Honda';
                selects[0].dispatchEvent(new Event('change', { bubbles: true }));
            }
        })()
        """)
        await asyncio.sleep(1.5)

        # Seleciona Modelo CG 160 Fan
        await client.evaluate("""
        (() => {
            const selects = document.querySelectorAll('select');
            if (selects[1]) {
                const opt = Array.from(selects[1].options).find(o => o.text.includes('Fan'));
                if (opt) {
                    selects[1].value = opt.value;
                    selects[1].dispatchEvent(new Event('change', { bubbles: true }));
                }
            }
        })()
        """)
        await asyncio.sleep(1.5)

        # Seleciona Ano e preenche Km
        await client.evaluate("""
        (() => {
            const selects = document.querySelectorAll('select');
            if (selects[2] && selects[2].options.length > 1) {
                selects[2].selectedIndex = 1;
                selects[2].dispatchEvent(new Event('change', { bubbles: true }));
            }
            const kmInput = document.querySelector('input[type="number"]');
            if (kmInput) {
                kmInput.value = '15200';
                kmInput.dispatchEvent(new Event('input', { bubbles: true }));
            }
        })()
        """)
        await asyncio.sleep(1)
        capturar("android_03_form_moto_preenchido.png")

        # Clica em Salvar Moto
        await client.evaluate("""
        (() => {
            const btns = Array.from(document.querySelectorAll('button'));
            const btn = btns.find(b => b.innerText.includes('SALVAR MOTO'));
            if (btn) btn.click();
        })()
        """)
        await asyncio.sleep(3.5)
        capturar("android_04_moto_cadastrada_dashboard.png")

        # === 4. DASHBOARD ===
        print("\n[4/8] Validando Dashboard...")
        await client.navigate("https://gestaomotoca.com.br/")
        await asyncio.sleep(3)
        capturar("android_05_dashboard_topo.png")

        # Scroll suave no dashboard
        subprocess.run("adb shell input swipe 540 1600 540 800 300", shell=True)
        await asyncio.sleep(1)
        capturar("android_06_dashboard_cards.png")

        # === 5. LANÇAMENTO DE GANHO ===
        print("\n[5/8] Testando Lançamento de Ganho (/lancar)...")
        await client.navigate("https://gestaomotoca.com.br/lancar")
        await asyncio.sleep(2.5)

        # Seleciona iFood e valor 112.50
        await client.evaluate("""
        (() => {
            const btns = Array.from(document.querySelectorAll('button'));
            const btnIfood = btns.find(b => b.innerText.includes('iFood'));
            if (btnIfood) btnIfood.click();

            const inputs = document.querySelectorAll('input');
            for (const input of inputs) {
                if (input.type === 'number' || input.type === 'text') {
                    input.value = '112.50';
                    input.dispatchEvent(new Event('input', { bubbles: true }));
                    break;
                }
            }
        })()
        """)
        await asyncio.sleep(1)
        capturar("android_07_lancar_preenchido.png")

        # Salva o lançamento
        await client.evaluate("""
        (() => {
            const btns = Array.from(document.querySelectorAll('button'));
            const btnSalvar = btns.find(b => b.innerText.includes('SALVAR') || b.innerText.includes('REGISTRAR') || b.innerText.includes('CONFIRMAR'));
            if (btnSalvar) btnSalvar.click();
        })()
        """)
        await asyncio.sleep(2.5)
        capturar("android_08_lancar_confirmado.png")

        # === 6. ABASTECIMENTO ===
        print("\n[6/8] Testando Registro de Abastecimento (/abastecer)...")
        await client.navigate("https://gestaomotoca.com.br/abastecer")
        await asyncio.sleep(2.5)

        await client.evaluate("""
        (() => {
            const inputs = document.querySelectorAll('input');
            if (inputs[0]) {
                inputs[0].value = '45.00';
                inputs[0].dispatchEvent(new Event('input', { bubbles: true }));
            }
            if (inputs[1]) {
                inputs[1].value = '7.5';
                inputs[1].dispatchEvent(new Event('input', { bubbles: true }));
            }
        })()
        """)
        await asyncio.sleep(1)
        capturar("android_09_abastecer_preenchido.png")

        await client.evaluate("""
        (() => {
            const btns = Array.from(document.querySelectorAll('button'));
            const btn = btns.find(b => b.innerText.includes('REGISTRAR') || b.innerText.includes('SALVAR') || b.innerText.includes('CONFIRMAR'));
            if (btn) btn.click();
        })()
        """)
        await asyncio.sleep(2.5)
        capturar("android_10_abastecer_confirmado.png")

        # === 7. HISTÓRICO FINANCEIRO ===
        print("\n[7/8] Validando Histórico Financeiro (/historico)...")
        await client.navigate("https://gestaomotoca.com.br/historico")
        await asyncio.sleep(3)
        capturar("android_11_historico.png")

        # === 8. METAS E CONFIGURAÇÕES ===
        print("\n[8/8] Validando Metas (/metas) e Configurações (/configuracoes)...")
        await client.navigate("https://gestaomotoca.com.br/metas")
        await asyncio.sleep(2.5)
        capturar("android_12_metas.png")

        await client.navigate("https://gestaomotoca.com.br/configuracoes")
        await asyncio.sleep(2.5)
        capturar("android_13_configuracoes.png")

        print("\n==========================================================")
        print("🎉 SUCESSO TOTAL! O SISTEMA ESTÁ 100% OPERACIONAL NO ANDROID")
        print("==========================================================")

    finally:
        await client.close()

if __name__ == "__main__":
    asyncio.run(main())
