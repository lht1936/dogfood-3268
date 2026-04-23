from playwright.sync_api import sync_playwright
import time
import random

class XhsScraper:
    def __init__(self, headless=True):
        self.headless = headless
        self.browser = None
        self.context = None
        self.page = None
    
    def random_sleep(self, min_seconds=1, max_seconds=3):
        time.sleep(random.uniform(min_seconds, max_seconds))
    
    def init_browser(self):
        if self.browser is None:
            playwright = sync_playwright().start()
            self.browser = playwright.chromium.launch(
                headless=self.headless,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-infobars',
                    '--no-sandbox',
                    '--disable-dev-shm-usage',
                ]
            )
            self.context = self.browser.new_context(
                viewport={'width': 1280, 'height': 800},
                user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                locale='zh-CN'
            )
            self.context.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                })
            """)
            self.page = self.context.new_page()
    
    def search_keyword(self, keyword, max_count=20):
        self.init_browser()
        
        results = []
        search_url = f"https://www.xiaohongshu.com/search_result?keyword={keyword}"
        
        try:
            print(f"正在搜索: {keyword}")
            self.page.goto(search_url, wait_until='networkidle', timeout=60000)
            self.random_sleep(2, 4)
            
            self._scroll_page()
            self.random_sleep(1, 2)
            
            posts = self._extract_posts()
            results.extend(posts)
            
            results = results[:max_count]
            print(f"获取到 {len(results)} 条结果")
            
        except Exception as e:
            print(f"搜索出错: {e}")
            import traceback
            traceback.print_exc()
        
        return results
    
    def _scroll_page(self, scroll_times=3):
        for i in range(scroll_times):
            self.page.evaluate('window.scrollBy(0, 500)')
            self.random_sleep(0.5, 1.5)
    
    def _extract_posts(self):
        posts = []
        
        try:
            items = self.page.query_selector_all('a[href*="/explore/"]')
            
            for item in items:
                try:
                    href = item.get_attribute('href')
                    if not href or '/explore/' not in href:
                        continue
                    
                    title_elem = item.query_selector('div[class*="title"]')
                    title = title_elem.inner_text() if title_elem else ""
                    
                    if not title:
                        continue
                    
                    desc_elem = item.query_selector('div[class*="desc"]')
                    description = desc_elem.inner_text() if desc_elem else ""
                    
                    img_elem = item.query_selector('img')
                    img_url = img_elem.get_attribute('src') if img_elem else ""
                    
                    author_elem = item.query_selector('div[class*="name"]')
                    author = author_elem.inner_text() if author_elem else ""
                    
                    likes_elem = item.query_selector('span[class*="like"]')
                    likes = likes_elem.inner_text() if likes_elem else "0"
                    
                    post_url = f"https://www.xiaohongshu.com{href}" if href.startswith('/') else href
                    
                    posts.append({
                        'title': title,
                        'description': description,
                        'image_url': img_url,
                        'author': author,
                        'likes': likes,
                        'url': post_url
                    })
                    
                except Exception as e:
                    print(f"提取单个帖子出错: {e}")
                    continue
                    
        except Exception as e:
            print(f"提取帖子列表出错: {e}")
        
        return posts
    
    def close(self):
        if self.browser:
            self.browser.close()
            self.browser = None
            self.context = None
            self.page = None

def search_xhs(keyword, max_count=20):
    scraper = XhsScraper(headless=True)
    try:
        results = scraper.search_keyword(keyword, max_count)
        return results
    finally:
        scraper.close()

if __name__ == "__main__":
    results = search_xhs("Python编程", max_count=5)
    for i, post in enumerate(results):
        print(f"\n{i+1}. {post['title']}")
        print(f"   作者: {post['author']}")
        print(f"   点赞: {post['likes']}")
        print(f"   链接: {post['url']}")
