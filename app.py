from flask import Flask, request, jsonify
import requests
import json

# 配置变量
BAIDU_API_KEY = "HpEd7MQSSIUMrd6M8J1B50yf"
BAIDU_SECRET_KEY = "xabp43wqq0MxZR81aeNAtygogt2OihS6"

app = Flask(__name__)

# 允许跨域
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,POST,OPTIONS')
    return response

def get_access_token():
    """
    使用 AK，SK 生成鉴权签名（Access Token）
    :return: access_token，或是None(如果错误)
    """
    url = "https://aip.baidubce.com/oauth/2.0/token"
    params = {"grant_type": "client_credentials", "client_id": BAIDU_API_KEY, "client_secret": BAIDU_SECRET_KEY}
    try:
        response = requests.post(url, params=params)
        return response.json().get("access_token")
    except Exception as e:
        print(f"获取access_token失败: {e}")
        return None

@app.route('/')
def index():
    """
    根路由，返回前端HTML页面
    """
    try:
        with open('index.html', 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"读取前端页面失败: {str(e)}", 500

@app.route('/api/recognize', methods=['POST'])
def recognize():
    """
    处理图片识别请求
    """
    try:
        # 获取请求数据
        data = request.get_json()
        if not data or 'image' not in data:
            return jsonify({"error": "缺少image参数"}), 400
        
        print(f"接收到识别请求，image长度: {len(data['image'])}")
        
        # 获取access_token
        access_token = get_access_token()
        if not access_token:
            return jsonify({"error": "获取access_token失败"}), 500
        
        print(f"获取到access_token: {access_token[:20]}...")
        
        # 构建API请求
        url = f"https://aip.baidubce.com/stream/2.0/image-classify/v1/object_recognition?access_token={access_token}"
        
        # 准备请求参数
        payload = {
            "image": data['image'],
            "search_mode": "auto",
            "search_result": False,
            "baike_result": data.get('baike_num', 0) > 0
        }
        
        # 发送请求
        headers = {'Content-Type': 'application/json'}
        print("="*50)
        print("发送请求到百度API")
        print(f"URL: {url}")
        print(f"请求参数: {json.dumps(payload, ensure_ascii=False)}")
        print(f"请求头: {dict(headers)}")
        
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            # 确保响应内容使用正确的编码
            response.encoding = 'utf-8'
            print(f"响应状态码: {response.status_code}")
            print(f"响应内容长度: {len(response.text)}")
            print(f"响应内容: '{response.text}'")
            print(f"响应头: {dict(response.headers)}")
            
            # 检查响应内容
            if not response.text:
                print("错误: 百度API返回空响应")
                return jsonify({"error": "百度API返回空响应"}), 500
            
            # 处理流式响应格式
            try:
                # 分割响应内容，提取每个JSON对象
                # 处理不同的分割情况
                parts = []
                if ' data:' in response.text:
                    parts = response.text.split(' data:')
                elif 'data:' in response.text:
                    parts = response.text.split('data:')
                else:
                    parts = [response.text]
                
                print(f"分割后得到 {len(parts)} 个部分")
                results = []
                full_description = ""
                
                for i, part in enumerate(parts):
                    part = part.strip()
                    if part:
                        print(f"处理第 {i+1} 部分: '{part[:100]}...'")
                        try:
                            # 尝试解析每个JSON对象
                            json_part = json.loads(part)
                            results.append(json_part)
                            print(f"第 {i+1} 部分解析成功: {json_part}")
                            
                            # 提取description字段，累积完整描述
                            if 'result' in json_part and isinstance(json_part['result'], dict):
                                if 'description' in json_part['result']:
                                    description = json_part['result']['description']
                                    if description:
                                        full_description += description
                                        print(f"累积描述: '{full_description}'")
                        except json.JSONDecodeError as e:
                            print(f"第 {i+1} 部分解析失败: {str(e)}")
                            continue
                
                # 检查是否有有效的结果
                if results:
                    # 构建识别结果
                    if full_description:
                        # 使用累积的完整描述
                        response_data = {
                            "result": [
                                {
                                    "name": full_description,
                                    "score": 0.99
                                }
                            ]
                        }
                        print(f"返回完整描述: '{full_description}'")
                        # 设置响应头确保中文编码正确
                        response = jsonify(response_data)
                        response.headers['Content-Type'] = 'application/json; charset=utf-8'
                        return response
                    else:
                        # 尝试使用最后一个结果
                        final_result = results[-1]
                        print(f"解析到 {len(results)} 个结果，使用最后一个: {final_result}")
                        
                        if 'result' in final_result:
                            result_data = final_result['result']
                            print(f"result字段内容: {result_data}")
                            
                            # 处理不同的result格式
                            if isinstance(result_data, dict):
                                # 如果result是字典，检查是否有description字段
                                if 'description' in result_data:
                                    description = result_data['description']
                                    # 构建符合前端预期的结果格式
                                    response_data = {
                                        "result": [
                                            {
                                                "name": description or "未知物体",
                                                "score": 0.99
                                            }
                                        ]
                                    }
                                    return jsonify(response_data)
                                else:
                                    # 如果没有description字段，返回整个result
                                    response_data = {
                                        "result": [
                                            {
                                                "name": str(result_data),
                                                "score": 0.99
                                            }
                                        ]
                                    }
                                    return jsonify(response_data)
                            elif isinstance(result_data, list):
                                # 如果result是列表，直接使用
                                response_data = {
                                    "result": result_data
                                }
                                return jsonify(response_data)
                            else:
                                # 其他情况
                                response_data = {
                                    "result": [
                                        {
                                            "name": str(result_data),
                                            "score": 0.99
                                        }
                                    ]
                                }
                                return jsonify(response_data)
                        else:
                            return jsonify({"error": f"百度API响应格式不符合预期: {final_result}"}), 500
                else:
                    return jsonify({"error": f"无法从百度API响应中解析出有效结果，响应内容: '{response.text[:200]}...'"}), 500
                    
            except Exception as e:
                print(f"处理流式响应错误: {str(e)}")
                return jsonify({"error": f"处理百度API响应时出错: {str(e)}"}), 500
        except requests.exceptions.RequestException as e:
            print(f"网络请求错误: {str(e)}")
            return jsonify({"error": f"网络请求错误: {str(e)}"}), 500
    except Exception as e:
        print(f"发生错误: {str(e)}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)