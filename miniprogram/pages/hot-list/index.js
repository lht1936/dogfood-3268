const app = getApp()

Page({
  data: {
    hotList: [],
    loading: true,
    error: false,
    errorMsg: ''
  },

  onLoad() {
    this.fetchHotList()
  },

  onPullDownRefresh() {
    this.fetchHotList().then(() => {
      wx.stopPullDownRefresh()
    })
  },

  fetchHotList() {
    this.setData({
      loading: true,
      error: false
    })

    return new Promise((resolve) => {
      wx.request({
        url: `${app.globalData.baseUrl}/weibo-hot`,
        method: 'GET',
        timeout: 15000,
        success: (res) => {
          console.log('微博热搜响应:', res)
          if (res.statusCode === 200 && res.data.code === 0) {
            const list = res.data.data || []
            const processedList = list.map(item => {
              let rankClass = ''
              if (item.rank <= 3) {
                rankClass = `rank-${item.rank}`
              }
              return {
                ...item,
                rankClass,
                hot_num: this.formatHotNum(item.hot_num)
              }
            })
            
            this.setData({
              hotList: processedList,
              loading: false
            })
          } else {
            this.setData({
              loading: false,
              error: true,
              errorMsg: res.data.message || '获取热搜失败'
            })
          }
        },
        fail: (err) => {
          console.error('请求失败:', err)
          this.setData({
            loading: false,
            error: true,
            errorMsg: '网络请求失败，请检查后端服务是否启动'
          })
        },
        complete: () => {
          resolve()
        }
      })
    })
  },

  formatHotNum(num) {
    if (!num) return '0'
    const n = parseInt(num)
    if (isNaN(n)) return num
    if (n >= 100000000) {
      return (n / 100000000).toFixed(1) + '亿'
    } else if (n >= 10000) {
      return (n / 10000).toFixed(1) + '万'
    }
    return n.toString()
  },

  onItemTap(e) {
    const { item } = e.currentTarget.dataset
    console.log('点击热搜:', item)
    
    wx.navigateTo({
      url: `/pages/search-result/index?keyword=${encodeURIComponent(item.title)}`
    })
  },

  onRetry() {
    this.fetchHotList()
  }
})
