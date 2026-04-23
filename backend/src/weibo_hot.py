import requests
from bs4 import BeautifulSoup
import re
import json

def get_weibo_hot():
    url = "https://s.weibo.com/top/summary"
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Referer": "https://weibo.com/",
        "Cookie": "SUB=_2AkMUg2qXf8NxqwFRmP8TyG7hZ01wjEJieKnZ1XkJRMxHRl-yT92ql1ltRB6N7jV8f2tG1e2y4Hf4j75fJtGqF6q; SUBP=0033WrSXqPxfM72-Ws9jqgMF55529P9D9WW6tOqJt4y8Z7f6sVn5o9a;"
    }
    
    try:
        print(f"正在请求微博热搜页面: {url}")
        response = requests.get(url, headers=headers, timeout=15)
        print(f"响应状态码: {response.status_code}")
        response.encoding = "utf-8"
        
        soup = BeautifulSoup(response.text, "lxml")
        
        hot_list = []
        
        items = soup.select('table tbody tr')
        print(f"找到 {len(items)} 个 tr 元素")
        
        for index, item in enumerate(items):
            try:
                tds = item.select('td')
                if len(tds) < 2:
                    continue
                
                rank_td = tds[0]
                content_td = tds[1]
                
                rank_text = rank_td.get_text(strip=True)
                if not rank_text or rank_text == '':
                    continue
                
                try:
                    rank = int(rank_text)
                except:
                    continue
                
                link = content_td.select_one('a')
                if not link:
                    continue
                
                title = link.get_text(strip=True)
                href = link.get("href", "")
                
                if not title:
                    continue
                
                if "置顶" in title:
                    continue
                
                hot_num_elem = content_td.select_one('span')
                hot_num = hot_num_elem.get_text(strip=True) if hot_num_elem else "0"
                
                hot_num_match = re.search(r'\d+', hot_num)
                if hot_num_match:
                    hot_num = hot_num_match.group()
                else:
                    hot_num = "0"
                
                hot_list.append({
                    "rank": rank,
                    "title": title,
                    "hot_num": hot_num,
                    "url": f"https://s.weibo.com{href}" if href.startswith("/") else href
                })
                
            except Exception as e:
                print(f"处理第 {index+1} 个元素出错: {e}")
                continue
        
        if not hot_list:
            print("尝试其他解析方式...")
            scripts = soup.find_all('script')
            for script in scripts:
                script_text = str(script)
                if 'window.__INITIAL_STATE__' in script_text:
                    print("找到包含 __INITIAL_STATE__ 的 script")
                    try:
                        json_match = re.search(r'window\.__INITIAL_STATE__\s*=\s*({.*?});', script_text, re.DOTALL)
                        if json_match:
                            json_str = json_match.group(1)
                            print(f"提取到JSON字符串长度: {len(json_str)}")
                            try:
                                data = json.loads(json_str)
                                print(f"JSON解析成功，类型: {type(data)}")
                                
                                if isinstance(data, dict):
                                    if 'topList' in data:
                                        print("找到 topList")
                                        for idx, item in enumerate(data['topList']):
                                            if idx >= 50:
                                                break
                                            title = item.get('word', '') or item.get('word_scheme', '')
                                            if title and "置顶" not in title:
                                                hot_num = str(item.get('num', 0))
                                                url = item.get('scheme', '') or item.get('url', '')
                                                if not url:
                                                    url = f"https://s.weibo.com/weibo?q={title}"
                                                
                                                hot_list.append({
                                                    "rank": idx + 1,
                                                    "title": title,
                                                    "hot_num": hot_num,
                                                    "url": url
                                                })
                                    elif 'data' in data:
                                        print("检查 data 字段")
                                        if isinstance(data['data'], dict) and 'topList' in data['data']:
                                            for idx, item in enumerate(data['data']['topList']):
                                                if idx >= 50:
                                                    break
                                                title = item.get('word', '') or item.get('word_scheme', '')
                                                if title and "置顶" not in title:
                                                    hot_num = str(item.get('num', 0))
                                                    url = item.get('scheme', '') or item.get('url', '')
                                                    if not url:
                                                        url = f"https://s.weibo.com/weibo?q={title}"
                                                    
                                                    hot_list.append({
                                                        "rank": idx + 1,
                                                        "title": title,
                                                        "hot_num": hot_num,
                                                        "url": url
                                                    })
                            except json.JSONDecodeError as e:
                                print(f"JSON解析失败: {e}")
                                print(f"JSON片段: {json_str[:200]}...")
                    except Exception as e:
                        print(f"提取JSON失败: {e}")
                    
                    break
        
        print(f"最终获取到 {len(hot_list)} 条热搜")
        return hot_list
    
    except Exception as e:
        print(f"获取微博热搜失败: {e}")
        import traceback
        traceback.print_exc()
        return []

if __name__ == "__main__":
    print("测试微博热搜获取...")
    hot = get_weibo_hot()
    print(f"\n共获取到 {len(hot)} 条热搜")
    for item in hot[:10]:
        print(f"{item['rank']}. {item['title']} ({item['hot_num']})")
