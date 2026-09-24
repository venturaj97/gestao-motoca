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
            <span class="material-symbols-outlined text-sm text-primary-container">gavel</span>
            <span class="font-label text-[10px] font-black tracking-widest text-primary-container uppercase">
              Documento Oficial
            </span>
          </div>
          <h1 class="font-headline text-3xl sm:text-4xl font-black tracking-tight text-on-surface uppercase">
            Termos de Uso e Condições Gerais
          </h1>
          <p class="text-xs text-on-surface-variant font-label tracking-wide">
            Última atualização: Setembro de 2026
          </p>
        </header>

        <!-- Seção 1 -->
        <section class="space-y-3">
          <h2 class="font-headline text-lg sm:text-xl font-bold text-primary-container uppercase flex items-center gap-2">
            <span>1.</span> Objeto da Plataforma
          </h2>
          <p class="text-sm leading-relaxed text-on-surface-variant">
            O <strong>Gestão Motoca</strong> é uma aplicação de gestão operacional e financeira projetada especificamente para entregadores, motoboys e motociclistas autônomos. A plataforma fornece ferramentas para registro de faturamento, controle de despesas de rua, monitoramento de odômetro, consumo de combustível, planos de manutenção preventiva e metas financeiras.
          </p>
        </section>

        <!-- Seção 2 -->
        <section class="space-y-3">
          <h2 class="font-headline text-lg sm:text-xl font-bold text-primary-container uppercase flex items-center gap-2">
            <span>2.</span> Cadastro e Responsabilidade pelo Acesso
          </h2>
          <p class="text-sm leading-relaxed text-on-surface-variant">
            Para usufruir dos recursos, o usuário deve criar uma conta informando um endereço de e-mail operacional válido e uma senha confidencial.
          </p>
          <ul class="list-disc pl-5 text-sm text-on-surface-variant space-y-1.5">
            <li>O usuário é o único responsável pela guarda e confidencialidade de sua chave de acesso.</li>
            <li>Todos os dados e lançamentos inseridos (corridas, gastos, km e abastecimentos) são de exclusiva responsabilidade do próprio usuário.</li>
            <li>É proibido ceder, compartilhar ou vender a sua conta a terceiros.</li>
          </ul>
        </section>

        <!-- Seção 3 -->
        <section class="space-y-3">
          <h2 class="font-headline text-lg sm:text-xl font-bold text-primary-container uppercase flex items-center gap-2">
            <span>3.</span> Planos, Assinaturas e Pagamentos
          </h2>
          <p class="text-sm leading-relaxed text-on-surface-variant">
            A plataforma disponibiliza um <strong>Plano Gratuito</strong> (com recursos essenciais de lançamento e controle) e o <strong>Plano PRO</strong> (com relatórios avançados de inteligência financeira, comparativos de faturamento e metas expandidas).
          </p>
          <div class="bg-surface-container-low p-4 rounded-xl border border-outline-variant/40 space-y-2 text-sm text-on-surface-variant">
            <p><strong>• Processamento de Pagamentos:</strong> Os pagamentos do Plano PRO são processados por gateways de pagamento seguros e homologados (como InfinitePay, Stripe e Mercado Pago). O Gestão Motoca não armazena números de cartões de crédito em seus servidores.</p>
            <p><strong>• Cancelamento sem Multa:</strong> A assinatura pode ser cancelada a qualquer momento diretamente pelo painel do usuário, sem incidência de taxa rescisória ou fidelidade forçada. Ao cancelar, o acesso PRO permanece ativo até o fim do período já faturado.</p>
            <p><strong>• Direito de Arrependimento:</strong> Em conformidade com o artigo 49 do Código de Defesa do Consumidor (CDC), o usuário poderá solicitar o reembolso integral da sua primeira contratação do Plano PRO em até 7 (sete) dias corridos após a confirmação do pagamento, mediante solicitação ao suporte.</p>
          </div>
        </section>

        <!-- Seção 4 -->
        <section class="space-y-3">
          <h2 class="font-headline text-lg sm:text-xl font-bold text-primary-container uppercase flex items-center gap-2">
            <span>4.</span> Isenção de Vínculo Empregatício e Parcerias
          </h2>
          <p class="text-sm leading-relaxed text-on-surface-variant">
            O Gestão Motoca é uma ferramenta de produtividade totalmente <strong>independente</strong>. O uso da plataforma <strong>não cria nenhum vínculo empregatício, societário ou representativo</strong> entre o usuário e o Gestão Motoca, nem entre o Gestão Motoca e aplicativos de entrega ou logística terceiros (incluindo, mas não se limitando a: iFood, Rappi, Uber, 99Moto, Lalamove ou Loggi).
          </p>
        </section>

        <!-- Seção 5 -->
        <section class="space-y-3">
          <h2 class="font-headline text-lg sm:text-xl font-bold text-primary-container uppercase flex items-center gap-2">
            <span>5.</span> Disponibilidade e Manutenção do Serviço
          </h2>
          <p class="text-sm leading-relaxed text-on-surface-variant">
            Empregamos esforços contínuos para manter o sistema disponível 24 horas por dia, 7 dias por semana. Entretanto, por se tratar de serviço online, o acesso pode sofrer eventuais instabilidades temporárias decorrentes de manutenção técnica, falhas de conectividade de rede do usuário ou indisponibilidade de serviços de terceiros.
          </p>
        </section>

        <!-- Seção 6 -->
        <section class="space-y-3">
          <h2 class="font-headline text-lg sm:text-xl font-bold text-primary-container uppercase flex items-center gap-2">
            <span>6.</span> Propriedade Intelectual
          </h2>
          <p class="text-sm leading-relaxed text-on-surface-variant">
            A marca Gestão Motoca, códigos-fonte, logotipos, elementos visuais e designs da interface são de propriedade exclusiva de seus desenvolvedores. É expressamente proibida a engenharia reversa, clonagem ou reprodução não autorizada do serviço.
          </p>
        </section>

        <!-- Seção 7 -->
        <section class="space-y-3">
          <h2 class="font-headline text-lg sm:text-xl font-bold text-primary-container uppercase flex items-center gap-2">
            <span>7.</span> Canal de Contato e Foro
          </h2>
          <p class="text-sm leading-relaxed text-on-surface-variant">
            Para dúvidas ou solicitações a respeito destes termos, entre em contato através do e-mail oficial <a href="mailto:contato@gestaomotoca.com.br" class="text-primary-container font-bold underline">contato@gestaomotoca.com.br</a>. Fica eleito o foro da comarca da capital do estado de domicílio do desenvolvedor para dirimir quaisquer controvérsias decorrentes destes Termos de Uso.
          </p>
        </section>
      </article>

      <div class="mt-12 pt-6 border-t border-outline-variant/40 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-on-surface-variant">
        <p>© 2026 Gestão Motoca. Todos os direitos reservados.</p>
        <div class="flex items-center gap-4">
          <router-link to="/privacidade" class="text-primary-container hover:underline">Política de Privacidade</router-link>
          <span>•</span>
          <button type="button" @click="voltar" class="text-primary-container hover:underline">Voltar</button>
        </div>
      </div>
    </main>
  </div>
</template>
