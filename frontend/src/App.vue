<script setup>
import { ref, nextTick, onMounted } from 'vue'
import { askQuestion, fetchHealth } from './api.js'
import ChatMessage from './components/ChatMessage.vue'

const messages = ref([])
const question = ref('')
const loading = ref(false)
const error = ref('')
const health = ref(null)
const thread = ref(null)

const examples = [
  'Combien de jours de télétravail par semaine ?',
  'Quel est le préavis de démission pour un cadre ?',
  'Quel est le plafond de remboursement pour un repas ?',
  'Tous les combien de jours faut-il renouveler son mot de passe ?',
]

onMounted(async () => {
  health.value = await fetchHealth()
})

async function scrollDown() {
  await nextTick()
  thread.value?.scrollTo({ top: thread.value.scrollHeight, behavior: 'smooth' })
}

async function send(text) {
  const q = (text ?? question.value).trim()
  if (!q || loading.value) return
  error.value = ''
  messages.value.push({ role: 'user', text: q })
  question.value = ''
  loading.value = true
  await scrollDown()
  try {
    const res = await askQuestion(q)
    messages.value.push({ role: 'assistant', text: res.answer, sources: res.sources })
  } catch (e) {
    error.value = e.message || 'Le service est injoignable. Vérifiez que le backend tourne.'
  } finally {
    loading.value = false
    await scrollDown()
  }
}

function onKeydown(e) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    send()
  }
}
</script>

<template>
  <div class="shell">
    <header class="head">
      <div class="head__brand">
        <span class="head__mark">M</span>
        <div>
          <h1 class="head__title">Assistant base de connaissances</h1>
          <p class="head__sub">Groupe Meridian · questions RH, IT &amp; procédures</p>
        </div>
      </div>
      <div class="head__meta" v-if="health">
        <span class="pill">{{ health.n_documents }} documents</span>
        <span class="pill pill--mono">emb:{{ health.embedding }}</span>
        <span class="pill pill--mono">llm:{{ health.llm }}</span>
      </div>
    </header>

    <main class="thread" ref="thread">
      <!-- Etat vide : une invitation a agir, pas une decoration -->
      <section v-if="!messages.length" class="empty">
        <p class="empty__lead">
          Posez une question sur les règles internes. Chaque réponse s'appuie sur
          des documents et cite ses <span class="empty__hl">sources</span>.
        </p>
        <div class="empty__examples">
          <button
            v-for="ex in examples"
            :key="ex"
            class="chip"
            @click="send(ex)"
          >{{ ex }}</button>
        </div>
      </section>

      <div class="stream" v-else>
        <ChatMessage v-for="(m, i) in messages" :key="i" :message="m" />
        <div v-if="loading" class="typing">
          <span></span><span></span><span></span>
        </div>
      </div>
    </main>

    <footer class="composer">
      <p v-if="error" class="composer__error">{{ error }}</p>
      <div class="composer__row">
        <textarea
          v-model="question"
          class="composer__input"
          rows="1"
          placeholder="Écrivez votre question…"
          @keydown="onKeydown"
          :disabled="loading"
        ></textarea>
        <button
          class="composer__send"
          :disabled="loading || !question.trim()"
          @click="send()"
          aria-label="Envoyer la question"
        >
          Demander
        </button>
      </div>
      <p class="composer__hint">Entrée pour envoyer · Maj+Entrée pour un retour à la ligne</p>
    </footer>
  </div>
</template>

<style scoped>
.shell {
  max-width: 780px;
  margin: 0 auto;
  height: 100%;
  display: grid;
  grid-template-rows: auto 1fr auto;
  padding: 0 20px;
}

/* -------- header -------- */
.head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  padding: 22px 4px 16px;
  border-bottom: 1px solid var(--line);
  flex-wrap: wrap;
}
.head__brand { display: flex; align-items: center; gap: 14px; }
.head__mark {
  width: 42px; height: 42px;
  border-radius: 10px;
  background: var(--accent);
  color: #fff;
  display: grid; place-items: center;
  font-family: 'Newsreader', serif;
  font-size: 24px;
  font-weight: 500;
}
.head__title {
  font-family: 'Newsreader', serif;
  font-weight: 500;
  font-size: 21px;
  margin: 0;
  letter-spacing: -.01em;
}
.head__sub { margin: 2px 0 0; font-size: 12.5px; color: var(--muted); }
.head__meta { display: flex; gap: 6px; flex-wrap: wrap; }
.pill {
  font-size: 11.5px;
  color: var(--muted);
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 999px;
  padding: 3px 10px;
}
.pill--mono { font-family: var(--mono); }

/* -------- thread -------- */
.thread { overflow-y: auto; padding: 22px 0; }
.stream { display: grid; gap: 20px; }

/* -------- empty state -------- */
.empty { max-width: 560px; margin: 6vh auto 0; text-align: center; }
.empty__lead { font-size: 17px; line-height: 1.6; color: var(--ink); }
.empty__hl { color: var(--source); font-weight: 600; }
.empty__examples {
  margin-top: 22px;
  display: flex; flex-wrap: wrap; gap: 8px; justify-content: center;
}
.chip {
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 999px;
  padding: 8px 14px;
  font-size: 13px;
  color: var(--ink);
  transition: border-color .15s, transform .15s;
}
.chip:hover { border-color: var(--accent); transform: translateY(-1px); }

/* -------- typing indicator -------- */
.typing { display: flex; gap: 5px; padding: 6px 2px; }
.typing span {
  width: 7px; height: 7px; border-radius: 50%;
  background: var(--faint);
  animation: blink 1.2s infinite ease-in-out both;
}
.typing span:nth-child(2) { animation-delay: .2s; }
.typing span:nth-child(3) { animation-delay: .4s; }
@keyframes blink { 0%, 80%, 100% { opacity: .25; } 40% { opacity: 1; } }

/* -------- composer -------- */
.composer { padding: 12px 0 18px; border-top: 1px solid var(--line); }
.composer__error {
  margin: 0 0 8px;
  font-size: 13px;
  color: #b42318;
  background: #fef3f2;
  border: 1px solid #fecdc9;
  border-radius: 8px;
  padding: 8px 12px;
}
.composer__row { display: flex; gap: 10px; align-items: flex-end; }
.composer__input {
  flex: 1;
  resize: none;
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 12px 14px;
  font-size: 15px;
  line-height: 1.4;
  color: var(--ink);
  background: var(--card);
  max-height: 140px;
  outline: none;
  transition: border-color .15s, box-shadow .15s;
}
.composer__input:focus {
  border-color: var(--accent);
  box-shadow: 0 0 0 3px rgba(47, 111, 106, .12);
}
.composer__send {
  border: none;
  background: var(--accent);
  color: #fff;
  font-weight: 600;
  font-size: 14.5px;
  padding: 12px 20px;
  border-radius: 12px;
  transition: background .15s, opacity .15s;
}
.composer__send:hover:not(:disabled) { background: var(--accent-ink); }
.composer__send:disabled { opacity: .45; cursor: not-allowed; }
.composer__hint { margin: 8px 2px 0; font-size: 11.5px; color: var(--faint); }
</style>
