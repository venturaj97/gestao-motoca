<script setup lang="ts">
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useMotoStore } from '@/stores/moto'
import { useThemeStore } from '@/stores/theme'
import { computed, ref } from 'vue'
import ModalSuporte from '@/components/ModalSuporte.vue'
import InstallPwaBanner from '@/components/InstallPwaBanner.vue'

const router    = useRouter()
const route     = useRoute()
const auth      = useAuthStore()
const motoStore = useMotoStore()
const theme     = useThemeStore()

const mostrarSuporte = ref(false)


const navItems = [
  { name: 'dashboard',     label: 'Início',     icon: 'dashboard'   },
  { name: 'historico',     label: 'Histórico',  icon: 'history'     },
  { name: 'lancar',        label: 'Lançar',     icon: 'add_box'     },
  { name: 'metas',         label: 'Metas',      icon: 'flag'        },
]

const primeiroNome = computed(() => {
  const nome = auth.usuario?.nome ?? ''
  return nome.split(' ')[0].toUpperCase()
})

const nomeMoto = computed(() => {
  const m = motoStore.motoAtiva
  if (!m) return null
  const marca  = m.marca_manual  ?? ''
  const modelo = m.modelo_manual ?? ''
  return [marca, modelo].filter(Boolean).join(' ') || null
})

const isPlanoAtivo = computed(() => {
  return route.name === 'plano' || route.path === '/plano' || (route.name === 'configuracoes' && route.query.aba === 'PLANO')
})

const isSuporteAtivo = computed(() => {
  return route.name === 'suporte' || route.path === '/suporte' || (route.name === 'configuracoes' && route.query.aba === 'SUPORTE')
})

const isConfigAtivo = computed(() => {
  return (route.name === 'configuracoes' || route.path === '/configuracoes') && !isPlanoAtivo.value && !isSuporteAtivo.value
})

function isActive(name: string) {
  if (name === 'configuracoes') return isConfigAtivo.value
  if (name === 'plano') return isPlanoAtivo.value
  if (name === 'suporte') return isSuporteAtivo.value
  return route.name === name
}

function navIconStyle(name: string): Record<string, string> {
  return isActive(name) ? { fontVariationSettings: '"FILL" 1' } : {}
}

function logout() {
  auth.logout()
  motoStore.limpar()
  router.push({ name: 'login' })
}
</script>

<template>
  <!-- ═══════════════════════════════════════════════════════════
       App Shell: Sidebar (desktop) + Bottom Nav (mobile)
  ════════════════════════════════════════════════════════════ -->
  <div class="app-layout">

    <!-- ══ SIDEBAR – visível apenas em desktop (≥1024px) ══ -->
    <aside class="sidebar">
      <!-- Logo / Marca -->
      <div class="sidebar-brand">
        <div class="flex items-center">
          <div class="sidebar-avatar">
            <span class="font-headline font-black text-sm">
              {{ primeiroNome.charAt(0) }}
            </span>
          </div>
        </div>

        <div class="w-full pt-1">
          <button
            v-if="auth.ehPro"
            class="w-full rounded-md bg-amber-500/15 hover:bg-amber-500/25 px-2.5 py-1 text-[10px] font-headline font-bold tracking-wider text-amber-300 border border-amber-500/30 uppercase whitespace-nowrap text-center flex items-center justify-center gap-1.5 cursor-pointer transition-all"
            title="Plano PRO Ativo"
            @click="router.push({ name: 'plano' })"
          >
            <span class="material-symbols-outlined text-[14px]">verified</span>
            <span>PLANO PRO</span>
          </button>
          <button
            v-else
            class="w-full rounded-md bg-primary-container hover:brightness-110 px-2.5 py-1 text-[10px] font-headline font-black tracking-wider text-on-primary-fixed uppercase transition-all shadow-xs whitespace-nowrap text-center flex items-center justify-center gap-1.5 cursor-pointer active:scale-95"
            title="Assinar Gestão Motoca PRO"
            @click="router.push({ name: 'plano' })"
          >
            <span class="material-symbols-outlined text-[14px]">workspace_premium</span>
            <span>SEJA PRO</span>
          </button>
        </div>
      </div>

      <!-- Info Moto -->
      <div v-if="nomeMoto" class="sidebar-moto-badge">
        <span class="material-symbols-outlined text-sm">two_wheeler</span>
        <span class="font-label text-[10px] font-bold tracking-wider uppercase truncate">{{ nomeMoto }}</span>
      </div>

      <div class="sidebar-divider" />

      <!-- Nav links -->
      <nav class="sidebar-nav">
        <button
          v-for="item in navItems"
          :key="item.name"
          class="sidebar-nav-item"
          :class="{ 'sidebar-nav-item--active': isActive(item.name) }"
          @click="router.push({ name: item.name })"
        >
          <span
            class="material-symbols-outlined text-xl"
            :style="navIconStyle(item.name)"
          >{{ item.icon }}</span>
          <span class="font-label text-[11px] font-bold tracking-[0.12em] uppercase">{{ item.label }}</span>
        </button>
      </nav>

      <!-- Spacer -->
      <div class="flex-1" />

      <!-- Rodapé sidebar: config + tema + logout -->
      <div class="sidebar-footer">
        <button
          class="sidebar-footer-btn hover:text-primary-container"
          :class="{ 'sidebar-footer-btn--active': isPlanoAtivo }"
          title="Meu Plano PRO"
          @click="router.push({ name: 'plano' })"
        >
          <span
            class="material-symbols-outlined text-xl"
            :style="isPlanoAtivo ? { fontVariationSettings: '\'FILL\' 1' } : {}"
          >workspace_premium</span>
          <span class="font-label text-[11px] font-bold tracking-widest uppercase">Plano</span>
        </button>

        <button
          class="sidebar-footer-btn"
          :class="{ 'sidebar-footer-btn--active': isConfigAtivo }"
          title="Configurações"
          @click="router.push({ name: 'configuracoes' })"
        >
          <span
            class="material-symbols-outlined text-xl"
            :style="isConfigAtivo ? { fontVariationSettings: '\'FILL\' 1' } : {}"
          >settings</span>
          <span class="font-label text-[11px] font-bold tracking-widest uppercase">Config</span>
        </button>

        <button
          class="sidebar-footer-btn"
          :title="theme.escuro ? 'Ativar modo claro' : 'Ativar modo escuro'"
          @click="theme.alternarTema"
        >
          <span class="material-symbols-outlined text-xl">
            {{ theme.escuro ? 'light_mode' : 'dark_mode' }}
          </span>
          <span class="font-label text-[11px] font-bold tracking-widest uppercase">Tema</span>
        </button>

        <button
          class="sidebar-footer-btn sidebar-footer-btn--danger"
          title="Sair"
          @click="logout"
        >
          <span class="material-symbols-outlined text-xl">logout</span>
          <span class="font-label text-[11px] font-bold tracking-widest uppercase">Sair</span>
        </button>
      </div>
    </aside>

    <!-- ══ CONTEÚDO PRINCIPAL ══ -->
    <div class="main-area">
      <!-- Topbar mobile -->
      <header class="topbar-mobile">
        <div class="flex items-center gap-1.5 min-w-0">
          <button
            v-if="route.name !== 'dashboard'"
            class="topbar-icon-btn text-on-surface-variant hover:text-primary-container shrink-0"
            title="Voltar"
            @click="router.back()"
          >
            <span class="material-symbols-outlined text-2xl">arrow_back</span>
          </button>
          <div class="w-7 h-7 rounded-md bg-surface-container-highest flex items-center justify-center shrink-0">
            <span class="font-headline font-black text-primary-container text-xs">
              {{ primeiroNome.charAt(0) }}
            </span>
          </div>
        </div>

        <div class="flex items-center gap-1 shrink-0">
          <button
            v-if="auth.ehPro"
            class="rounded-md bg-amber-500/15 px-2 py-1 text-[9px] font-headline font-bold text-amber-300 border border-amber-500/30 uppercase whitespace-nowrap flex items-center gap-1 transition-all"
            title="Plano PRO Ativo"
            @click="router.push({ name: 'plano' })"
          >
            <span class="material-symbols-outlined text-[13px]">verified</span>
            <span>PRO</span>
          </button>
          <button
            v-else
            class="rounded-md bg-primary-container hover:brightness-110 px-2.5 py-1 text-[9px] font-headline font-black text-on-primary-fixed uppercase shadow-xs whitespace-nowrap flex items-center justify-center gap-1 transition-all active:scale-95 cursor-pointer"
            title="Assinar Gestão Motoca PRO"
            @click="router.push({ name: 'plano' })"
          >
            <span class="material-symbols-outlined text-[13px]">workspace_premium</span>
            <span>SEJA PRO</span>
          </button>
          <button
            class="topbar-icon-btn text-emerald-400 hover:text-emerald-300"
            :class="{ 'topbar-icon-btn--active': isSuporteAtivo }"
            title="Suporte"
            @click="router.push({ name: 'suporte' })"
          >
            <span
              class="material-symbols-outlined text-xl"
              :style="isSuporteAtivo ? { fontVariationSettings: '\'FILL\' 1' } : {}"
            >support_agent</span>
          </button>
          <button
            class="topbar-icon-btn"
            :class="{ 'topbar-icon-btn--active': isConfigAtivo }"
            title="Configurações"
            @click="router.push({ name: 'configuracoes' })"
          >
            <span
              class="material-symbols-outlined text-xl"
              :style="isConfigAtivo ? { fontVariationSettings: '\'FILL\' 1' } : {}"
            >settings</span>
          </button>
          <button
            class="topbar-icon-btn"
            :title="theme.escuro ? 'Ativar modo claro' : 'Ativar modo escuro'"
            @click="theme.alternarTema"
          >
            <span class="material-symbols-outlined text-xl">
              {{ theme.escuro ? 'light_mode' : 'dark_mode' }}
            </span>
          </button>
          <button
            class="topbar-icon-btn topbar-icon-btn--danger"
            title="Sair"
            @click="logout"
          >
            <span class="material-symbols-outlined text-xl">logout</span>
          </button>
        </div>
      </header>

      <!-- Slot principal: cada view renderiza aqui -->
      <div class="px-4 max-w-4xl mx-auto w-full">
        <InstallPwaBanner />
      </div>
      <slot />
    </div>



    <!-- Modal de Suporte -->
    <ModalSuporte
      :mostrar-modal="mostrarSuporte"
      @fechar="mostrarSuporte = false"
    />

    <!-- ══ BOTTOM NAV – visível apenas em mobile (<1024px) ══ -->
    <nav class="bottom-nav">
      <button
        v-for="item in navItems"
        :key="item.name"
        class="bottom-nav-item"
        :class="{ 'bottom-nav-item--active': isActive(item.name) }"
        @click="router.push({ name: item.name })"
      >
        <span
          class="material-symbols-outlined"
          :style="navIconStyle(item.name)"
        >{{ item.icon }}</span>
        <span class="font-label text-[9px] font-bold uppercase tracking-[0.08em] mt-0.5">
          {{ item.label }}
        </span>
      </button>
    </nav>
  </div>
</template>

<style scoped>
/* ─── Layout Shell ───────────────────────────────────────── */
.app-layout {
  display: flex;
  min-height: 100dvh;
  background: rgb(var(--color-background));
}

/* ─── Sidebar (desktop only) ─────────────────────────────── */
.sidebar {
  display: none;
}

@media (min-width: 1024px) {
  .sidebar {
    display: flex;
    flex-direction: column;
    width: 220px;
    min-height: 100dvh;
    position: sticky;
    top: 0;
    height: 100dvh;
    background: rgb(var(--color-surface-container-low));
    border-right: 1px solid rgb(var(--color-outline-variant));
    padding: 1.5rem 0 1rem 0;
    z-index: 40;
    flex-shrink: 0;
  }
}

.sidebar-brand {
  display: flex;
  flex-direction: column;
  align-items: stretch;
  gap: 0.75rem;
  padding: 0 1.25rem;
  margin-bottom: 1.25rem;
}

.sidebar-avatar {
  width: 2.25rem;
  height: 2.25rem;
  background: rgb(var(--color-primary-container) / 0.15);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  color: rgb(var(--color-primary-container));
}

.sidebar-title {
  font-family: var(--font-headline, 'Chakra Petch', sans-serif);
  font-weight: 900;
  font-size: 13px;
  letter-spacing: 0.12em;
  line-height: 1.1;
  text-transform: uppercase;
  color: rgb(var(--color-on-surface));
}

.sidebar-title--accent {
  color: rgb(var(--color-primary-container));
}

.sidebar-moto-badge {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin: 0 1rem 1rem;
  padding: 0.5rem 0.75rem;
  background: rgb(var(--color-primary-container) / 0.08);
  border-radius: 0.5rem;
  border: 1px solid rgb(var(--color-primary-container) / 0.3);
  color: rgb(var(--color-primary-container));
}

.sidebar-divider {
  height: 1px;
  background: rgb(var(--color-outline-variant));
  margin: 0 1rem 1rem;
}

.sidebar-nav {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  padding: 0 0.75rem;
}

.sidebar-nav-item {
  display: flex;
  align-items: center;
  gap: 0.875rem;
  padding: 0.75rem 0.875rem;
  border-radius: 0.5rem;
  cursor: pointer;
  transition: all 0.15s ease;
  color: rgb(var(--color-on-surface-variant));
  background: transparent;
  border: none;
  width: 100%;
  text-align: left;
}

.sidebar-nav-item:hover {
  background: rgb(var(--color-surface-container));
  color: rgb(var(--color-on-surface));
}

.sidebar-nav-item--active {
  background: rgb(var(--color-primary-container) / 0.12);
  color: rgb(var(--color-primary-container));
  font-weight: 700;
}

.sidebar-footer {
  padding: 0.75rem;
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  border-top: 1px solid rgb(var(--color-outline-variant));
  margin-top: 0.5rem;
}

.sidebar-footer-btn {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.625rem 0.875rem;
  cursor: pointer;
  transition: all 0.15s ease;
  color: rgb(var(--color-on-surface-variant));
  background: transparent;
  border: none;
  width: 100%;
  text-align: left;
}

.sidebar-footer-btn:hover {
  background: rgb(var(--color-surface-container));
  color: rgb(var(--color-on-surface));
}

.sidebar-footer-btn--active {
  background: rgb(var(--color-primary-container) / 0.12);
  color: rgb(var(--color-primary-container));
  font-weight: 700;
}

.sidebar-footer-btn--danger:hover {
  background: rgb(var(--color-error-container));
  color: rgb(var(--color-on-error-container));
}

/* ─── Main area ──────────────────────────────────────────── */
.main-area {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  overflow-x: clip;
  padding-top: calc(3.75rem + env(safe-area-inset-top, 0px));
  padding-bottom: calc(5.5rem + env(safe-area-inset-bottom, 0px));
  padding-left: env(safe-area-inset-left, 0px);
  padding-right: env(safe-area-inset-right, 0px);
}

@media (min-width: 1024px) {
  .main-area {
    padding-top: 0;
    padding-bottom: 0;
    padding-left: 0;
    padding-right: 0;
  }
}

/* ─── Topbar Mobile ──────────────────────────────────────── */
.topbar-mobile {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: env(safe-area-inset-top, 0px);
  padding-left: max(0.75rem, env(safe-area-inset-left, 0px));
  padding-right: max(0.75rem, env(safe-area-inset-right, 0px));
  padding-bottom: 0;
  height: calc(3.75rem + env(safe-area-inset-top, 0px));
  background: rgb(var(--color-background));
  border-bottom: 1px solid rgb(var(--color-outline-variant) / 0.3);
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 50;
  transform: translateZ(0);
  -webkit-transform: translateZ(0);
}

@media (min-width: 1024px) {
  .topbar-mobile {
    display: none;
  }
}

.topbar-icon-btn {
  color: rgb(var(--color-on-surface-variant));
  background: transparent;
  border: none;
  cursor: pointer;
  min-width: 32px;
  min-height: 32px;
  padding: 0.2rem;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 0.5rem;
  transition: all 0.15s ease;
  touch-action: manipulation;
}

.topbar-icon-btn:active {
  transform: scale(0.92);
  background: rgb(var(--color-surface-container-high) / 0.5);
}

.topbar-icon-btn:hover,
.topbar-icon-btn--active {
  color: rgb(var(--color-primary-container));
  background: rgb(var(--color-surface-container));
}

.topbar-icon-btn--danger:hover {
  color: rgb(var(--color-secondary));
  background: rgb(var(--color-secondary) / 0.1);
}

/* ─── Bottom Nav (mobile only) ───────────────────────────── */
.bottom-nav {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  z-index: 50;
  height: calc(5rem + env(safe-area-inset-bottom, 0px));
  padding-bottom: env(safe-area-inset-bottom, 0px);
  background: rgb(var(--color-surface));
  border-top: 1px solid rgb(var(--color-outline-variant));
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  box-shadow: 0 -2px 10px rgb(0 0 0 / 0.06);
  transform: translateZ(0);
  -webkit-transform: translateZ(0);
  will-change: transform;
}

@media (min-width: 1024px) {
  .bottom-nav {
    display: none;
  }
}

.bottom-nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  width: 100%;
  border: none;
  background: transparent;
  cursor: pointer;
  transition: background 0.1s, color 0.1s;
  color: rgb(var(--color-on-surface-variant));
}

.bottom-nav-item:hover {
  background: rgb(var(--color-surface-container));
}

.bottom-nav-item--active {
  background: rgb(var(--color-primary-container));
  color: rgb(var(--color-on-primary-fixed));
}
</style>
