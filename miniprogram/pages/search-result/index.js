const app = getApp()

Page({
  data: {
    keyword: '',
    posts: [],
    loading: true,
    error: false,
    errorMsg: '',
    count: 0
  },

  onLoad(options) {
    const keyword = decodeURIComponent(options.keyword || '')
    this.setData({ keyword })
    wx.setNavigationBarTitle({
      title: `小红书: ${keyword}`
    })
    this.searchXhs()
  },

  searchXhs() {
    const { keyword } = this.data
    
    this.setData({
      loading: true,
      error: false
    })

    wx.showLoading({
      title: '搜索中...',
      mask: true
    })

    wx.request({
      url: `${app.globalData.baseUrl}/xhs-search`,
      method: 'POST',
      data: {
        keyword: keyword,
        max_count: 20
      },
      header: {
        'Content-Type': 'application/json'
      },
      timeout: 120000,
      success: (res) => {
        console.log('小红书搜索响应:', res)
        if (res.statusCode === 200 && res.data.code === 0) {
          const posts = res.data.data || []
          this.setData({
            posts: posts,
            count: res.data.count || posts.length,
            loading: false
          })
        } else {
          this.setData({
            loading: false,
            error: true,
            errorMsg: res.data.message || '搜索失败'
          })
        }
      },
      fail: (err) => {
        console.error('搜索失败:', err)
        this.setData({
          loading: false,
          error: true,
          errorMsg: '网络请求失败，请检查后端服务是否启动'
        })
      },
      complete: () => {
        wx.hideLoading()
      }
    })
  },

  onItemTap(e) {
    const { item } = e.currentTarget.dataset
    console.log('点击帖子:', item)
    
    if (item.url) {
      wx.setClipboardData({
        data: item.url,
        success: () => {
          wx.showToast({
            title: '链接已复制',
            icon: 'success'
          })
        }
      })
    }
  },

  onRetry() {
    this.searchXhs()
  },

  onRefresh() {
    this.searchXhs()
  }
})
