# -*- coding: utf-8 -*-
"""
迪士尼RAG助手 Web应用

提供一个简单的Web界面，让用户可以与迪士尼RAG助手进行交互。
"""
import os
import sys
import importlib.util
from flask import Flask, render_template, request, jsonify

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 使用importlib动态导入1-disney_bot模块
module_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '1-disney_bot.py')
spec = importlib.util.spec_from_file_location("disney_bot", module_path)
disney_bot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(disney_bot)

# 从动态导入的模块中获取需要的函数和变量
build_knowledge_base = disney_bot.build_knowledge_base
rag_ask = disney_bot.rag_ask
DOCS_DIR = disney_bot.DOCS_DIR
IMG_DIR = disney_bot.IMG_DIR

# 创建Flask应用实例
app = Flask(__name__)

# 全局变量，用于存储知识库
metadata_store = None
text_index = None
image_index = None

# 预加载知识库函数
def load_knowledge_base():
    """加载知识库"""
    global metadata_store, text_index, image_index
    print("正在加载迪士尼知识库...")
    metadata_store, text_index, image_index = build_knowledge_base(DOCS_DIR, IMG_DIR)
    print("知识库加载完成，Web应用准备就绪!")

@app.route('/')
def index():
    """首页路由，返回HTML页面"""
    return render_template('index.html')

@app.route('/ask', methods=['POST'])
def ask_question():
    """处理用户提问的API端点"""
    try:
        # 获取用户问题
        data = request.get_json()
        query = data.get('question', '')
        
        if not query or not query.strip():
            return jsonify({
                'success': False,
                'error': '请输入有效的问题'
            })
        
        # 调用RAG助手进行问答
        answer = rag_ask(
            query=query,
            metadata_store=metadata_store,
            text_index=text_index,
            image_index=image_index
        )
        
        return jsonify({
            'success': True,
            'answer': answer
        })
    except Exception as e:
        print(f"处理问题时出错: {e}")
        return jsonify({
            'success': False,
            'error': f'处理问题时出错: {str(e)}'
        })

if __name__ == '__main__':
    # 确保templates目录存在
    if not os.path.exists('templates'):
        os.makedirs('templates')
        
        # 创建index.html文件
        index_html = '''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>迪士尼客服RAG助手</title>
    <style>
        body {
            font-family: 'Microsoft YaHei', 'PingFang SC', sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 900px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .header {
            text-align: center;
            margin-bottom: 30px;
            padding: 20px;
            background-color: #fff;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .header h1 {
            color: #0066cc;
            margin: 0;
        }
        .chat-container {
            background-color: #fff;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            padding: 20px;
            margin-bottom: 20px;
        }
        .chat-history {
            max-height: 400px;
            overflow-y: auto;
            margin-bottom: 20px;
            padding: 10px;
            border: 1px solid #e0e0e0;
            border-radius: 5px;
            min-height: 100px;
        }
        .message {
            margin-bottom: 15px;
            padding: 10px;
            border-radius: 5px;
        }
        .user-message {
            background-color: #e6f2ff;
            text-align: right;
            margin-left: 20%;
        }
        .bot-message {
            background-color: #f0f0f0;
            margin-right: 20%;
        }
        .input-area {
            display: flex;
            gap: 10px;
        }
        #question-input {
            flex: 1;
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-size: 16px;
        }
        #ask-button {
            padding: 10px 20px;
            background-color: #0066cc;
            color: white;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
            transition: background-color 0.3s;
        }
        #ask-button:hover {
            background-color: #0052a3;
        }
        #ask-button:disabled {
            background-color: #cccccc;
            cursor: not-allowed;
        }
        .loading {
            text-align: center;
            padding: 10px;
            color: #666;
        }
        .footer {
            text-align: center;
            margin-top: 20px;
            color: #666;
            font-size: 14px;
        }
        /* 响应式设计 */
        @media (max-width: 600px) {
            .user-message, .bot-message {
                margin-left: 0;
                margin-right: 0;
            }
            .input-area {
                flex-direction: column;
            }
            #ask-button {
                width: 100%;
            }
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>迪士尼客服RAG助手</h1>
        <p>欢迎咨询迪士尼乐园相关问题，我将为您提供专业的回答</p>
    </div>
    
    <div class="chat-container">
        <div class="chat-history" id="chat-history">
            <div class="message bot-message">
                您好！我是迪士尼客服助手，请问有什么可以帮助您的吗？
            </div>
        </div>
        
        <div class="input-area">
            <input type="text" id="question-input" placeholder="请输入您的问题..." autofocus>
            <button id="ask-button">发送</button>
        </div>
    </div>
    
    <div class="footer">
        <p>© 2024 迪士尼客服RAG助手</p>
    </div>
    
    <script>
        document.addEventListener('DOMContentLoaded', function() {
            const questionInput = document.getElementById('question-input');
            const askButton = document.getElementById('ask-button');
            const chatHistory = document.getElementById('chat-history');
            
            // 添加回车键发送功能
            questionInput.addEventListener('keypress', function(e) {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    askQuestion();
                }
            });
            
            // 发送按钮点击事件
            askButton.addEventListener('click', askQuestion);
            
            async function askQuestion() {
                const question = questionInput.value.trim();
                if (!question) return;
                
                // 清空输入框
                questionInput.value = '';
                
                // 添加用户问题到聊天记录
                addMessageToHistory('user', question);
                
                // 添加加载提示
                const loadingElement = document.createElement('div');
                loadingElement.className = 'message bot-message loading';
                loadingElement.textContent = '正在思考中...';
                chatHistory.appendChild(loadingElement);
                scrollToBottom();
                
                // 禁用按钮防止重复提交
                askButton.disabled = true;
                
                try {
                    // 发送请求到服务器
                    const response = await fetch('/ask', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify({ question: question })
                    });
                    
                    const data = await response.json();
                    
                    // 移除加载提示
                    chatHistory.removeChild(loadingElement);
                    
                    // 添加回复到聊天记录
                    if (data.success) {
                        addMessageToHistory('bot', data.answer);
                    } else {
                        addMessageToHistory('bot', '抱歉，处理您的问题时出错: ' + data.error);
                    }
                } catch (error) {
                    // 移除加载提示
                    chatHistory.removeChild(loadingElement);
                    
                    // 添加错误信息到聊天记录
                    addMessageToHistory('bot', '抱歉，网络请求失败，请稍后再试');
                    console.error('Error:', error);
                } finally {
                    // 启用按钮
                    askButton.disabled = false;
                }
            }
            
            function addMessageToHistory(sender, content) {
                const messageElement = document.createElement('div');
                messageElement.className = `message ${sender}-message`;
                
                // 处理换行符
                const formattedContent = content.replace(/\n/g, '<br>');
                messageElement.innerHTML = formattedContent;
                
                chatHistory.appendChild(messageElement);
                scrollToBottom();
            }
            
            function scrollToBottom() {
                chatHistory.scrollTop = chatHistory.scrollHeight;
            }
        });
    </script>
</body>
</html>
        '''
        
        with open(os.path.join('templates', 'index.html'), 'w', encoding='utf-8') as f:
            f.write(index_html)
    
    # 加载知识库
    load_knowledge_base()
    
    # 启动Flask应用
    print("启动迪士尼RAG助手Web应用...")
    print("请访问 http://127.0.0.1:5003 开始使用")
    app.run(debug=True, host='0.0.0.0', port=5003)