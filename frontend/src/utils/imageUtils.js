// 图片工具模块
// 自动处理图片路径，图片不存在时显示占位图

export function getImageUrl(cardId, imageType = 'char') {
  const basePath = '/assets/images'
  
  if (imageType === 'char') {
    return `${basePath}/chars/${cardId}.svg`
  } else if (imageType === 'scene') {
    return `${basePath}/scenes/${cardId}.svg`
  } else if (imageType === 'skill') {
    return `${basePath}/skills/${cardId}.svg`
  }
  return `${basePath}/misc/${cardId}.svg`
}

export function getPlaceholderUrl(type = 'default') {
  return `/assets/images/placeholder/${type}.svg`
}

// 根据稀有度获取占位图类型
export function getPlaceholderTypeByRarity(rarity) {
  const typeMap = {
    'N': 'n',
    'R': 'r',
    'SR': 'sr',
    'SSR': 'ssr',
    'UR': 'ur'
  }
  return typeMap[rarity] || 'r'
}

// 检查图片是否加载成功
export function checkImage(url) {
  return new Promise((resolve) => {
    const img = new Image()
    img.onload = () => resolve(true)
    img.onerror = () => resolve(false)
    img.src = url
  })
}

// 批量预加载图片
export async function preloadImages(urls) {
  const results = {}
  for (const url of urls) {
    results[url] = await checkImage(url)
  }
  return results
}

// 生成角色卡片背景色
export function getRarityColor(rarity) {
  const colors = {
    'N': '#95a5a6',
    'R': '#3498db',
    'SR': '#9b59b6',
    'SSR': '#f39c12',
    'UR': '#e74c3c'
  }
  return colors[rarity] || colors['R']
}

// 生成阵营颜色
export function getFactionColor(faction) {
  const colors = {
    'yangzhou': '#3498db',
    'zhan': '#e67e22',
    'tianji': '#9b59b6',
    'beifa': '#e74c3c',
    'jiuge': '#2c3e50'
  }
  return colors[faction] || '#95a5a6'
}

// 生成占位图SVG
export function generatePlaceholderSvg(name, rarity, faction) {
  const bgColor = getRarityColor(rarity)
  const factionColor = getFactionColor(faction)
  const initial = name ? name[0] : '?'
  
  return `data:image/svg+xml,${encodeURIComponent(`
    <svg xmlns="http://www.w3.org/2000/svg" width="200" height="280" viewBox="0 0 200 280">
      <defs>
        <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" style="stop-color:${bgColor};stop-opacity:0.3"/>
          <stop offset="100%" style="stop-color:${factionColor};stop-opacity:0.3"/>
        </linearGradient>
      </defs>
      <rect width="200" height="280" fill="url(#bg)" rx="15"/>
      <circle cx="100" cy="100" r="60" fill="${bgColor}" opacity="0.5"/>
      <text x="100" y="115" font-size="60" font-weight="bold" fill="white" text-anchor="middle">${initial}</text>
      <text x="100" y="220" font-size="18" font-weight="bold" fill="white" text-anchor="middle">${name || '未知'}</text>
      <text x="100" y="250" font-size="14" fill="${bgColor}" text-anchor="middle">${rarity}</text>
      <text x="100" y="270" font-size="12" fill="#95a5a6" text-anchor="middle">[占位图]</text>
    </svg>
  `)}`
}

// 场景背景映射
export const SCENE_IMAGES = {
  'group_chat': '/assets/images/scenes/group_chat.png',
  'shaokao': '/assets/images/scenes/shaokao.png',
  'yangzhou_mengpin': '/assets/images/scenes/yangzhou_mengpin.png',
  'fanzhuo': '/assets/images/scenes/fanzhuo.png',
  'zhoufu': '/assets/images/scenes/zhoufu.png',
  'jiuge_meeting': '/assets/images/scenes/jiuge_meeting.png',
  'beifa_front': '/assets/images/scenes/beifa_front.png',
  'tianji_street': '/assets/images/scenes/tianji_street.png'
}

export function getSceneImage(sceneId) {
  return SCENE_IMAGES[sceneId] || SCENE_IMAGES['group_chat']
}

// 角色头像映射
export const CHARACTER_IMAGES = {
  'lin_kai': '/assets/images/chars/lin_kai.svg',
  'hong_gong': '/assets/images/chars/hong_gong.svg',
  'lin_lord': '/assets/images/chars/lin_lord.svg',
  'cao_prime': '/assets/images/chars/cao_prime.svg',
  'qing_jun': '/assets/images/chars/qing_jun.svg',
  'hua_luo': '/assets/images/chars/hua_luo.svg',
  'shen_ji': '/assets/images/chars/shen_ji.svg',
  'feng_zi': '/assets/images/chars/feng_zi.svg',
  'b_lin': '/assets/images/chars/b_lin.svg',
  'xiao_luo_ke': '/assets/images/chars/xiao_luo_ke.svg',
  'zhan_fengyun': '/assets/images/chars/zhan_fengyun.svg',
  'zhan_feifei': '/assets/images/chars/zhan_feifei.svg',
  'fanzhuo_hufa': '/assets/images/chars/fanzhuo_hufa.svg',
  'zhan_accountant': '/assets/images/chars/zhan_accountant.svg',
  'tianji_hanjiangxue': '/assets/images/chars/tianji_hanjiangxue.svg',
  'tianji_qing': '/assets/images/chars/tianji_qing.svg',
  'tianji_xi': '/assets/images/chars/tianji_xi_custom.jpg',
  'tianji_huoren': '/assets/images/chars/tianji_huoren.svg',
  'beifa': '/assets/images/chars/beifa.svg',
  'captain': '/assets/images/chars/captain.svg',
  'nan_guimi': '/assets/images/chars/nan_guimi.svg',
  'beifa_advisor': '/assets/images/chars/beifa_advisor.svg',
  'jiuge_pishen': '/assets/images/chars/jiuge_pishen.svg',
  'jiuge_xiaoshuai': '/assets/images/chars/jiuge_xiaoshuai.svg',
  'jiuge_feng_lixi': '/assets/images/chars/jiuge_feng_lixi.svg',
  'jiuge_ziyuan': '/assets/images/chars/jiuge_ziyuan.svg',
  'jiuge_wenshu': '/assets/images/chars/jiuge_wenshu.svg'
}

export function getCharacterImage(cardId) {
  return CHARACTER_IMAGES[cardId] || null
}

// 图片组件Vue组件
export const ImageMixin = {
  data() {
    return {
      imageLoaded: {},
      imageError: {}
    }
  },
  methods: {
    handleImageLoad(url) {
      this.$set(this.imageLoaded, url, true)
    },
    handleImageError(url) {
      this.$set(this.imageError, url, true)
    },
    getImageSrc(imagePath, fallbackGenerator) {
      if (this.imageError[imagePath]) {
        return fallbackGenerator ? fallbackGenerator() : getPlaceholderUrl('default')
      }
      return imagePath
    }
  }
}