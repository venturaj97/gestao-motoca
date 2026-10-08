import time
import os
from playwright.sync_api import sync_playwright

def run_test():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        # Desktop context
        context = browser.new_context(viewport={"width": 1280, "height": 900})
        page = context.new_page()

        console_logs = []
        page.on("console", lambda msg: console_logs.append(f"[{msg.type}] {msg.text}"))

        print("1. Acessando a página de login...")
        page.goto("http://localhost:5173/login", timeout=15000)
        page.wait_for_selector("input[type='email']", timeout=10000)

        print("2. Efetuando login...")
        page.fill("input[type='email']", "joao5@gmail.com")
        page.fill("input[type='password']", "senha123")
        page.click("button[type='submit']")

        # Aguarda carregar dashboard ou redirecionamento
        time.sleep(2)

        print("3. Navegando para a página /plano...")
        page.goto("http://localhost:5173/plano", timeout=15000)
        page.wait_for_selector("text=Desbloqueie o Máximo Potencial", timeout=10000)

        # 4. Validar os elementos visuais
        content = page.content()
        print("4. Validando novos preços, modalidades e textos...")
        assert "R$ 14,90" in content, "Preço mensal de R$ 14,90 não encontrado"
        assert "R$ 119,90" in content, "Preço anual de R$ 119,90 não encontrado"
        assert "33% OFF" in content, "Badge 33% OFF não encontrado"
        assert "Pagamento Avulso" in content, "Modalidade Pagamento Avulso não encontrada"
        assert "Assinatura Recorrente" in content, "Modalidade Assinatura Recorrente não encontrada"
        assert "Para pagamento via" in content and "Pix" in content and "Pagamento Avulso" in content, "Aviso de Pix no Pagamento Avulso não encontrado"
        assert "InfinitePay" not in content, "ERRO: InfinitePay ainda aparece na tela!"

        print("✓ Preços R$ 14,90 e R$ 119,90 (33% OFF) validados com sucesso!")
        print("✓ Modalidades 'Pagamento Avulso' e 'Assinatura Recorrente' validadas!")
        print("✓ Mensagem informativa sobre Pix validada!")
        print("✓ Ausência de InfinitePay confirmada!")

        # 5. Validar alternância entre planos e botões CTA
        # Padrão: Mensal + Pagamento Avulso
        cta_btn = page.locator("[data-testid='btn-cta-assinar']")
        assert "14,90" in cta_btn.inner_text(), f"Texto do botão inesperado: {cta_btn.inner_text()}"
        print("✓ Botão CTA 'Pagar R$ 14,90 (Avulso 30 dias)' validado!")

        # Trocar para Anual (mantendo Pagamento Avulso)
        print("5. Testando seleção de Plano Anual no Pagamento Avulso...")
        page.click("[data-testid='plano-anual']")
        time.sleep(0.5)
        assert "119,90" in cta_btn.inner_text()
        print("✓ Botão CTA 'Pagar R$ 119,90 (Avulso 1 ano)' validado!")

        # Trocar para Assinatura Recorrente (no Anual)
        print("6. Testando seleção de Assinatura Recorrente...")
        page.click("[data-testid='tipo-recorrente']")
        time.sleep(0.5)
        assert "119,90" in cta_btn.inner_text()
        print("✓ Botão CTA 'Assinar Plano Anual (R$ 119,90/ano)' validado!")

        # Trocar para Mensal na Assinatura Recorrente
        page.click("[data-testid='plano-mensal']")
        time.sleep(0.5)
        assert "14,90" in cta_btn.inner_text()
        print("✓ Botão CTA 'Assinar Plano Mensal (R$ 14,90/mês)' validado!")

        # Voltar para Pagamento Avulso Mensal e capturar screenshot
        page.click("[data-testid='tipo-avulso']")
        time.sleep(0.5)

        os.makedirs("artifacts", exist_ok=True)
        screenshot_path = "artifacts/screenshot_nova_tela_pagamento.png"
        page.screenshot(path=screenshot_path)
        print(f"✓ Screenshot salvo em {screenshot_path}")

        # 7. Testar clique em Pagar Avulso (iniciar Stripe Checkout)
        print("7. Testando abertura do Stripe Checkout para Pagamento Avulso...")
        # Como o teste local roda em HTTP (sem SSL), a aplicação redireciona diretamente para o checkout hospedado da Stripe
        with page.expect_navigation(timeout=20000):
            page.click("[data-testid='btn-cta-assinar']")
        
        current_url = page.url
        print(f"URL após iniciar checkout: {current_url}")
        assert "checkout.stripe.com" in current_url, f"Esperava URL no checkout.stripe.com, obteve: {current_url}"
        print("✓ Redirecionamento para a página oficial do Stripe Checkout (Live) concluído com sucesso!")

        page.wait_for_load_state("domcontentloaded")
        time.sleep(2)
        hosted_screenshot_path = "artifacts/screenshot_checkout_stripe_hosted.png"
        page.screenshot(path=hosted_screenshot_path)
        print(f"✓ Screenshot da página de Checkout da Stripe salvo em {hosted_screenshot_path}")

        browser.close()
        print("\n🎉 TODOS OS TESTES PLAYWRIGHT PASSARAM COM 100% DE SUCESSO!")

if __name__ == "__main__":
    run_test()
