from flask import Flask, jsonify, request
from flask_cors import CORS
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from weibo_hot import get_weibo_hot
from xhs_scraper import search_xhs

app = Flask(__name__)
CORS(app)

@app.route('/')
def index():
    return jsonify({
        "message": "Weibo Hot & Xiaohongshu API",
        "endpoints": {
            "/api/weibo-hot": "获取微博热搜",
            "/api/xhs-search": "搜索小红书帖子 (参数: keyword, max_count)"
        }
    })

@app.route('/api/weibo-hot', methods=['GET'])
def api_weibo_hot():
    try:
        hot_list = get_weibo_hot()
        return jsonify({
            "code": 0,
            "message": "success",
            "data": hot_list,
            "count": len(hot_list)
        })
    except Exception as e:
        return jsonify({
            "code": -1,
            "message": str(e),
            "data": []
        }), 500

@app.route('/api/xhs-search', methods=['GET', 'POST'])
def api_xhs_search():
    try:
        if request.method == 'POST':
            data = request.get_json()
            keyword = data.get('keyword', '')
            max_count = data.get('max_count', 20)
        else:
            keyword = request.args.get('keyword', '')
            max_count = int(request.args.get('max_count', 20))
        
        if not keyword:
            return jsonify({
                "code": -1,
                "message": "keyword 参数不能为空",
                "data": []
            }), 400
        
        results = search_xhs(keyword, max_count)
        
        return jsonify({
            "code": 0,
            "message": "success",
            "data": results,
            "count": len(results),
            "keyword": keyword
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({
            "code": -1,
            "message": str(e),
            "data": []
        }), 500

if __name__ == '__main__':
    print("=" * 50)
    print("Starting Weibo Hot & Xiaohongshu API Server")
    print("=" * 50)
    print(f"Endpoints:")
    print(f"  - http://localhost:9090/")
    print(f"  - http://localhost:9090/api/weibo-hot")
    print(f"  - http://localhost:9090/api/xhs-search?keyword=xxx")
    print("=" * 50)
    app.run(host='0.0.0.0', port=9090, debug=True)
