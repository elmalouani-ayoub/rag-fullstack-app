<script setup>
import SourceList from './SourceList.vue'

defineProps({
  message: { type: Object, required: true }, // { role, text, sources? }
})
</script>

<template>
  <div class="msg" :class="`msg--${message.role}`">
    <div class="msg__role">
      {{ message.role === 'user' ? 'Vous' : 'Assistant' }}
    </div>
    <div class="msg__bubble">
      <p class="msg__text">{{ message.text }}</p>
      <SourceList
        v-if="message.role === 'assistant' && message.sources"
        :sources="message.sources"
      />
    </div>
  </div>
</template>

<style scoped>
.msg { animation: rise .28s ease both; }
@keyframes rise {
  from { opacity: 0; transform: translateY(6px); }
  to   { opacity: 1; transform: none; }
}
.msg__role {
  font-size: 11px;
  letter-spacing: .1em;
  text-transform: uppercase;
  color: var(--faint);
  font-weight: 600;
  margin: 0 2px 6px;
}
.msg__bubble {
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  padding: 14px 16px;
  box-shadow: var(--shadow);
}
.msg--user .msg__bubble {
  background: var(--ink);
  border-color: var(--ink);
}
.msg--user .msg__text { color: #eef1f5; }
.msg--user { margin-left: auto; max-width: 78%; }
.msg--assistant { max-width: 100%; }
.msg__text {
  margin: 0;
  font-size: 15px;
  line-height: 1.6;
  white-space: pre-wrap;
}
</style>
