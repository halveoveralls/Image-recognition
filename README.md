# AI图片识别网站

一个基于百度智能云API的图片识别网站，支持用户上传图片并获取详细的识别结果。

## 功能特点

- **图片上传**：支持点击选择和拖拽上传图片
- **智能识别**：调用百度智能云"看图识万物"API，获取详细的图片描述
- **实时反馈**：显示加载状态和识别结果
- **极简风格**：使用原生CSS实现简洁美观的界面

## 技术栈

- **前端**：HTML5 + CSS3 + 原生JavaScript
- **后端**：Python + Flask
- **API**：百度智能云图片识别API

## 安装步骤

1. **克隆仓库**

   ```bash
   git clone https://github.com/your-username/ai-image-recognition.git
   cd ai-image-recognition
   ```

2. **创建虚拟环境**

   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate
   
   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **安装依赖**

   ```bash
   pip install flask requests
   ```

4. **配置百度API密钥**

   在 `app.py` 文件顶部修改以下配置：

   ```python
   # 百度API配置
   BAIDU_API_KEY = 'your_api_key'
   BAIDU_SECRET_KEY = 'your_secret_key'
   ```

   你需要在 [百度智能云控制台](https://console.bce.baidu.com/) 注册并创建应用，获取API Key和Secret Key。

## 运行项目

```bash
python app.py
```

然后在浏览器中打开 http://127.0.0.1:5000 即可使用。

## 使用方法

1. 在上传区域点击或拖拽图片
2. 点击"开始识别"按钮
3. 等待AI识别完成，查看识别结果

## 项目结构

```
ai-image-recognition/
├── app.py          # 后端Flask应用
├── index.html      # 前端页面
├── README.md       # 项目说明
└── .gitignore      # Git忽略文件
```

## 注意事项

- 本项目使用百度智能云API，需要有效的API密钥
- 识别结果的准确性取决于百度API的识别能力
- 大图片可能会导致识别时间较长

## 许可证

MIT License
