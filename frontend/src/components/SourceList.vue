<script setup>
// Element signature : les SOURCES d'une reponse, traitees comme des notes de bas
// de page numerotees. La numerotation encode une vraie information (chaque source
// est une reference distincte, classee par pertinence).
const props = defineProps({
  sources: { type: Array, required: true },
})

// "07-formation.md" -> "Formation"
function prettyDoc(doc) {
  return doc
    .replace(/\.md$/, '')
    .replace(/^\d+[-_]/, '')
    .replace(/[-_]/g, ' ')
    .replace(/\b\w/g, (c) => c.toUpperCase())
}
</script>

<template>
  <div class="sources" v-if="sources.length">
    <div class="sources__label">
      Sources <span class="sources__count">{{ sources.length }}</span>
    </div>
    <ol class="sources__list">
      <li v-for="(s, i) in sources" :key="s.chunk_id" class="source">
        <span class="source__marker">{{ i + 1 }}</span>
        <div class="source__body">
          <div class="source__head">
            <span class="source__doc">{{ prettyDoc(s.doc) }}</span>
            <span class="source__score" :title="`Similarite cosinus : ${s.score}`">
              {{ s.score.toFixed(2) }}
            </span>
          </div>
          <p class="source__snippet">{{ s.snippet }}</p>
        </div>
      </li>
    </ol>
  </div>
</template>

<style scoped>
.sources {
  margin-top: 14px;
  border-top: 1px solid var(--line);
  padding-top: 12px;
}
.sources__label {
  font-size: 12px;
  letter-spacing: .08em;
  text-transform: uppercase;
  color: var(--faint);
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 10px;
}
.sources__count {
  font-family: var(--mono);
  color: var(--source);
  background: var(--source-bg);
  border-radius: 999px;
  padding: 1px 8px;
  font-size: 11px;
}
.sources__list { list-style: none; margin: 0; padding: 0; display: grid; gap: 8px; }
.source {
  display: grid;
  grid-template-columns: 22px 1fr;
  gap: 10px;
  align-items: start;
}
.source__marker {
  font-family: var(--mono);
  font-size: 12px;
  color: var(--source);
  background: var(--source-bg);
  border: 1px solid #f0e0c8;
  width: 22px; height: 22px;
  border-radius: 6px;
  display: grid; place-items: center;
  margin-top: 2px;
}
.source__body {
  border: 1px solid var(--line);
  border-radius: 10px;
  padding: 8px 12px;
  background: #fbfcfd;
}
.source__head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 10px;
  margin-bottom: 3px;
}
.source__doc { font-weight: 600; font-size: 13.5px; color: var(--ink); }
.source__score {
  font-family: var(--mono);
  font-size: 11.5px;
  color: var(--muted);
}
.source__snippet {
  margin: 0;
  font-size: 13px;
  line-height: 1.5;
  color: var(--muted);
}
</style>
