<script setup lang="ts">
import { useRouter } from 'vue-router'
import ThemeToggle from '@/components/ThemeToggle.vue'

const router = useRouter()

function voltar() {
  if (window.history.length > 1) {
    router.back()
  } else {
    router.push({ name: 'inicio' })
  }
}
</script>

<template>
  <div class="min-h-screen bg-background text-on-surface font-body flex flex-col">
    <!-- Theme Toggle Flutuante -->
    <ThemeToggle />

    <!-- Header Fixo / Top Bar -->
    <header class="sticky top-0 z-20 bg-surface-container-low/95 backdrop-blur-md border-b border-outline-variant/50 px-4 py-3 sm:px-6 pr-16">
      <div class="max-w-4xl mx-auto flex items-center justify-between">
        <button
          type="button"
          @click="voltar"
          class="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-primary-container hover:underline cursor-pointer"
        >
          <span class="material-symbols-outlined text-lg">arrow_back</span>
          Voltar
        </button>
        <span class="font-headline font-black text-xs tracking-widest text-on-surface-variant uppercase">
          Gestão Motoca • Jurídico
        </span>
      </div>
    </header>

    <!-- Conteúdo Principal -->
    <main class="flex-1 max-w-4xl mx-auto w-full px-4 sm:px-6 py-8 sm:py-12">
      <article class="prose prose-invert max-w-none space-y-8">
        <header class="space-y-2 border-b border-outline-variant/40 pb-6">
          <div class="inline-flex items-center gap-2 px-3 py-1 bg-primary-container/10 border border-primary-container/30 rounded-full">
            <span class="material-symbols-outlined text-sm text-primary-container">shield</span>
            <span class="font-label text-[10px] font-black tracking-widest text-primary-container uppercase">
              Privacidade & LGPD
            </span>
          </div>
          <h1 class="font-headline text-3xl sm:text-4xl font-black tracking-tight text-on-surface uppercase">
            Política de Privacidade e Proteção de Dados
          </h1>
          <p class="text-xs text-on-surface-variant font-label tracking-wide">
            Em conformidade com a Lei Geral de Proteção de Dados Pessoais (LGPD - Lei nº 13.709/2018) • Última atualização: Setembro de 2026
          </p>
        </header>

        <!-- Introdução -->
        <section class="space-y-3">
          <p class="text-sm leading-relaxed text-on-surface-variant">
            Sua privacidade é prioridade máxima no <strong>Gestão Motoca</strong>. Esta política esclarece de maneira simples, transparente e direta como coletamos, tratamos e protegemos os seus dados quando você utiliza nossa aplicação móvel e web.
          </p>
        </section>

        <!-- Seção 1 -->
        <section class="space-y-3">
          <h2 class="font-headline text-lg sm:text-xl font-bold text-primary-container uppercase flex items-center gap-2">
            <span>1.</span> Dados que Coletamos
          </h2>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm">
            <div class="p-4 rounded-xl bg-surface-container-low border border-outline-variant/40 space-y-1.5">
              <h3 class="font-bold text-on-surface text-xs uppercase tracking-wider text-primary-container">Dados Cadastrais</h3>
              <p class="text-xs text-on-surface-variant">E-mail para autenticação e chave de acesso criptografada (hash seguro).</p>
            </div>
            <div class="p-4 rounded-xl bg-surface-container-low border border-outline-variant/40 space-y-1.5">
              <h3 class="font-bold text-on-surface text-xs uppercase tracking-wider text-primary-container">Dados Operacionais da Moto</h3>
              <p class="text-xs text-on-surface-variant">Modelo, ano, odômetro atual, histórico de abastecimentos, consumo (km/l) e trocas de óleo.</p>
            </div>
            <div class="p-4 rounded-xl bg-surface-container-low border border-outline-variant/40 space-y-1.5">
              <h3 class="font-bold text-on-surface text-xs uppercase tracking-wider text-primary-container">Dados Financeiros Inseridos</h3>
              <p class="text-xs text-on-surface-variant">Valores de faturamento diário, despesas operacionais de rua e metas financeiras cadastradas.</p>
            </div>
            <div class="p-4 rounded-xl bg-surface-container-low border border-outline-variant/40 space-y-1.5">
              <h3 class="font-bold text-on-surface text-xs uppercase tracking-wider text-primary-container">Dados Técnicos e Sessão</h3>
              <p class="text-xs text-on-surface-variant">Endereço IP para logs de segurança, dados de navegação local (tokens JWT e preferências de tema).</p>
            </div>
          </div>
        </section>

        <!-- Seção 2 -->
        <section class="space-y-3">
          <h2 class="font-headline text-lg sm:text-xl font-bold text-primary-container uppercase flex items-center gap-2">
            <span>2.</span> Finalidade do Tratamento dos Dados
          </h2>
          <p class="text-sm leading-relaxed text-on-surface-variant">
            Utilizamos os seus dados estritamente para:
          </p>
          <ul class="list-disc pl-5 text-sm text-on-surface-variant space-y-1.5">
            <li>Calcular seus relatórios de lucro líquido real, médias de rendimento e consumo de combustível.</li>
            <li>Alertar sobre trocas de óleo e revisões preventivas da sua motocicleta.</li>
            <li>Autenticar seu acesso e garantir a integridade da sua conta.</li>
            <li>Prestar suporte técnico operacional quando solicitado.</li>
          </ul>
        </section>

        <!-- Seção 3: Compromisso de Não Compartilhamento -->
        <section class="space-y-3">
          <div class="p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 space-y-2">
            <h2 class="font-headline text-base font-bold uppercase flex items-center gap-2 text-emerald-400">
              <span class="material-symbols-outlined text-lg">verified_user</span>
              <span>3.</span> Compromisso Antivenda de Dados
            </h2>
            <p class="text-xs leading-relaxed text-emerald-200/90">
              <strong>NUNCA vendemos, alugamos ou comercializamos seus dados pessoais ou financeiros com terceiros</strong>, nem com agências de publicidade, nem com aplicativos de entrega (iFood, Rappi, etc.). O sigilo dos seus ganhos e do seu trabalho é inviolável.
            </p>
          </div>
        </section>

        <!-- Seção 4: Pagamentos -->
        <section class="space-y-3">
          <h2 class="font-headline text-lg sm:text-xl font-bold text-primary-container uppercase flex items-center gap-2">
            <span>4.</span> Segurança nos Pagamentos (Pix e Cartões)
          </h2>
          <p class="text-sm leading-relaxed text-on-surface-variant">
            Para assinaturas do Plano PRO, utilizamos adquirentes e processadores de pagamento certificados internacionalmente no padrão PCI-DSS (como <strong>InfinitePay</strong>, <strong>Stripe</strong> e <strong>Mercado Pago</strong>).
          </p>
          <p class="text-xs leading-relaxed text-on-surface-variant bg-surface-container-low p-3 rounded-lg border border-outline-variant/40">
            Nenhum dado sensível de cartão de crédito (como número do cartão, CVV ou data de validade) é armazenado ou processado diretamente em nossos bancos de dados. Todo o processamento ocorre em ambiente criptografado de ponta a ponta dos gateways.
          </p>
        </section>

        <!-- Seção 5: Direitos LGPD -->
        <section class="space-y-3">
          <h2 class="font-headline text-lg sm:text-xl font-bold text-primary-container uppercase flex items-center gap-2">
            <span>5.</span> Seus Direitos como Titular (Art. 18 da LGPD)
          </h2>
          <p class="text-sm leading-relaxed text-on-surface-variant">
            Você tem total controle sobre suas informações. A qualquer momento, você pode:
          </p>
          <ul class="list-disc pl-5 text-sm text-on-surface-variant space-y-1.5">
            <li><strong>Confirmar a existência e acessar</strong> todos os dados mantidos na sua conta.</li>
            <li><strong>Corrigir e atualizar</strong> dados incompletos ou inexatos através da aba Configurações.</li>
            <li><strong>Solicitar a exclusão definitiva</strong> de sua conta e todos os registros associados, sem ônus ou burocracia.</li>
            <li><strong>Revogar o consentimento</strong> para tratamento dos dados a qualquer instante.</li>
          </ul>
        </section>

        <!-- Seção 6: Retenção e Exclusão -->
        <section class="space-y-3">
          <h2 class="font-headline text-lg sm:text-xl font-bold text-primary-container uppercase flex items-center gap-2">
            <span>6.</span> Retenção e Armazenamento
          </h2>
          <p class="text-sm leading-relaxed text-on-surface-variant">
            Seus dados são armazenados de forma segura em servidores protegidos por criptografia de dados em trânsito (SSL/HTTPS) e em repouso. Mantemos seus registros enquanto sua conta permanecer ativa. Caso solicite a exclusão de sua conta, seus dados operacionais e cadastrais serão eliminados em até 15 dias úteis, ressalvadas eventuais obrigações legais de guarda fiscal.
          </p>
        </section>

        <!-- Seção 7: Encarregado LGPD / Contato -->
        <section class="space-y-3">
          <h2 class="font-headline text-lg sm:text-xl font-bold text-primary-container uppercase flex items-center gap-2">
            <span>7.</span> Encarregado de Proteção de Dados (DPO) e Contato
          </h2>
          <p class="text-sm leading-relaxed text-on-surface-variant">
            Para exercer qualquer um dos seus direitos previstos na LGPD ou esclarecer dúvidas sobre esta política, entre em contato diretamente com o nosso Encarregado pelo tratamento de dados através do e-mail:
          </p>
          <div class="p-4 rounded-xl bg-surface-container-low border border-outline-variant/40 flex items-center gap-3">
            <div class="w-10 h-10 rounded-lg bg-primary-container text-on-primary-fixed flex items-center justify-center font-bold">
              <span class="material-symbols-outlined">email</span>
            </div>
            <div>
              <p class="text-xs font-bold uppercase tracking-wider text-on-surface">Encarregado LGPD (DPO)</p>
              <a href="mailto:contato@gestaomotoca.com.br" class="text-xs sm:text-sm font-mono text-primary-container hover:underline font-bold">
                contato@gestaomotoca.com.br
              </a>
            </div>
          </div>
        </section>
      </article>

      <div class="mt-12 pt-6 border-t border-outline-variant/40 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-on-surface-variant">
        <p>© 2026 Gestão Motoca. Todos os direitos reservados.</p>
        <div class="flex items-center gap-4">
          <router-link to="/termos" class="text-primary-container hover:underline">Termos de Uso</router-link>
          <span>•</span>
          <button type="button" @click="voltar" class="text-primary-container hover:underline">Voltar</button>
        </div>
      </div>
    </main>
  </div>
</template>
