<template>
  <div class="empty-view">
    <h2>{{ title }}</h2>
    <p>{{ message }}</p>
    <router-link v-if="link" :to="link" class="btn-primary">{{ linkText }}</router-link>
  </div>
</template>

<script setup>
defineProps({
  title: { type: String, default: '页面不存在' },
  message: { type: String, default: '您访问的页面不存在' },
  link: { type: String, default: '/' },
  linkText: { type: String, default: '返回首页' }
})
</script>

<style scoped>
.empty-view {
  text-align: center;
  padding: 4rem 2rem;
}

.empty-view h2 {
  color: #e74c3c;
  margin-bottom: 1rem;
}

.empty-view p {
  color: #95a5a6;
  margin-bottom: 2rem;
}
</style>