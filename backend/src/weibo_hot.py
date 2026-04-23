import requests
from bs4 import BeautifulSoup
import re

def get_weibo_hot():
    url = "https://s.weibo.com/top/summary"
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Referer": "https://weibo.com/"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.encoding = "utf-8"
        soup = BeautifulSoup(response.text, "lxml")
        
        hot_list = []
        items = soup.select(".td-02 a")
        
        for index, item in enumerate(items):
            title = item.get_text(strip=True)
            href = item.get("href", "")
            
            if not title or "置顶" in title:
                continue
            
            hot_num_elem = item.find_next_sibling("span")
            hot_num = hot_num_elem.get_text(strip=True) if hot_num_elem else "0"
            
            hot_num_match = re.search(r'\d+', hot_num)
            if hot_num_match:
                hot_num = hot_num_match.group()
            else:
                hot_num = "0"
            
            hot_list.append({
                "rank": len(hot_list) + 1,
                "title": title,
                "hot_num": hot_num,
                "url": f"https://s.weibo.com{href}" if href.startswith("/") else href
            })
            
            if len(hot_list) >= 50:
                break
        
        return hot_list
    
    except Exception as e:
        print(f"获取微博热搜失败: {e}")
        return []

if __name__ == "__main__":
    hot = get_weibo_hot()
    for item in hot[:10]:
        print(f"{item['rank']}. {item['title']} ({item['hot_num']})")
