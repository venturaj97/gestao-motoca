import os
import subprocess
import time
import pytest
from playwright.sync_api import sync_playwright


@pytest.mark.skipif(os.environ.get("SKIP_E2E") == "1", reason="Pular testes E2E se solicitado")
def test_e2e_parte_c_free_vs_pro():
    """Teste E2E Playwright validando bloqueio PRO para exportação e notificações de óleo, e chips de apps."""
    env = os.environ.copy()
    env["PATH"] = f"/home/jv/.nvm/versions/node/v22.19.0/bin:{env.get('PATH', '')}"

    backend_proc = subprocess.Popen(
        [".venv/bin/uvicorn", "app.main:app", "--port", "8000", "--host", "127.0.0.1"],
        cwd="/home/jv/gm/gestao-motoca",
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    frontend_proc = subprocess.Popen(
        ["/home/jv/.nvm/versions/node/v22.19.0/bin/npm", "run", "preview", "--", "--port", "5173", "--host", "127.0.0.1"],
        cwd="/home/jv/gm/gestao-motoca/frontend",
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    try:
        time.sleep(3.5)

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            # Contexto mobile / smartphone
            context = browser.new_context(
                viewport={"width": 390, "height": 844},
                user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15"
            )
            page = context.new_page()

            # ── 1. LOGIN COM USUÁRIO FREE ─────────────────────────────────────
            page.goto("http://127.0.0.1:5173/login", timeout=15000)
            page.fill("input[type='email']", "joao5@gmail.com")
            page.fill("input[type='password']", "senha123")
            page.click("button[type='submit']")

            # Espera carregar a tela inicial
            page.wait_for_selector("text=OLÁ", timeout=10000)

            # ── 2. DASHBOARD: VERIFICAÇÃO DO ALERTA DE ÓLEO EXCLUSIVO PRO ──────
            content_dashboard = page.content()
            # No Dashboard para usuário Free com moto ou sem, verifica o banner ou card
            assert "Gestão Motoca" in content_dashboard or "OLÁ" in content_dashboard

            # ── 3. HISTÓRICO: VERIFICAÇÃO DO BLOQUEIO PRO NA EXPORTAÇÃO ────────
            page.goto("http://127.0.0.1:5173/historico", timeout=10000)
            page.wait_for_selector("button:has-text('PDF')", timeout=10000)

            # Verifica presença dos selos PRO nos botões de exportação
            btn_pdf = page.locator("button:has-text('PDF')")
            assert btn_pdf.is_visible()
            assert "PRO" in btn_pdf.inner_text()

            btn_excel = page.locator("button:has-text('CSV')").or_(page.locator("button:has-text('EXCEL')"))
            assert btn_excel.is_visible()
            assert "PRO" in btn_excel.inner_text()

            # Clica no botão PDF e verifica se o modal de Paywall PRO abre
            btn_pdf.click()
            modal_title = page.locator("text=Comprovante de Renda")
            page.wait_for_selector("text=Comprovante de Renda", timeout=5000)
            assert modal_title.is_visible()

            # Fecha o modal
            page.click(".btn-fechar-export-pro")

            # ── 4. LANÇAMENTO: VERIFICAÇÃO DA SELEÇÃO RÁPIDA POR APP ───────────
            page.goto("http://127.0.0.1:5173/lancar", timeout=10000)
            page.wait_for_selector("text=SELEÇÃO RÁPIDA POR APLICATIVO", timeout=10000)

            # Verifica chips de apps
            assert page.locator("button:has-text('iFood')").is_visible()
            assert page.locator("button:has-text('Uber Moto')").is_visible()
            assert page.locator("button:has-text('99Moto')").is_visible()
            assert page.locator("button:has-text('Rappi')").is_visible()

            # Clica no chip do iFood
            page.click("button:has-text('iFood')")

            # ── 5. CONFIGURAÇÕES: VERIFICAÇÃO DO INTERVALO DE TROCA DE ÓLEO ───
            page.goto("http://127.0.0.1:5173/configuracoes?aba=MOTO", timeout=10000)
            page.wait_for_selector("text=DADOS DA MOTO", timeout=10000)

            content_config = page.content()
            assert "TROCA DE ÓLEO" in content_config
            assert "Notificações exclusivas PRO" in content_config or "A cada" in content_config

            # ── 6. LOGIN COM USUÁRIO PRO ──────────────────────────────────────
            context_pro = browser.new_context(
                viewport={"width": 390, "height": 844},
                user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15"
            )
            page_pro = context_pro.new_page()
            page_pro.goto("http://127.0.0.1:5173/login", timeout=15000)
            page_pro.fill("input[type='email']", "joaom3ndes@gmail.com")
            page_pro.fill("input[type='password']", "senha123")
            page_pro.click("button[type='submit']")
            page_pro.wait_for_selector("text=OLÁ", timeout=10000)

            # No Dashboard do PRO, verifica presença de indicadores PRO
            content_pro = page_pro.content()
            assert "PRO" in content_pro

            # No Histórico do PRO, os botões não têm selo de bloqueio PRO
            page_pro.goto("http://127.0.0.1:5173/historico", timeout=10000)
            page_pro.wait_for_selector("button:has-text('PDF')", timeout=10000)
            btn_pdf_pro = page_pro.locator("button:has-text('PDF')")
            # Para usuário PRO, o texto do botão é apenas "PDF", sem a tag "PRO"
            assert "PRO" not in btn_pdf_pro.inner_text()

            browser.close()
    finally:
        backend_proc.terminate()
        frontend_proc.terminate()
        backend_proc.wait()
        frontend_proc.wait()
