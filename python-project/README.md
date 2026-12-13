# AI Agent环境准备

1.安装node、Python
2、运行.venv\Scripts\Activate.ps1激活环境，

```bash
.venv\Scripts\Activate.ps1
```

如果提示阻止脚本，就运行下方命令放行

```bash
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

之后再重新执行激活命令,激活环境是为了把python权限控制在这个项目下，防止污染全局。激活成功后终端会看到(.venv)  前缀。

# 安装agent依赖

```bash
pip install -r requirements.txt
```
如果缺少依赖，就用pip install继续安装依赖
```
1.langgraph 用来搭建 Agent 的状态流转图。Agent 循环（思考 → 调用工具 → 拿到结果 → 继续思考 / 结束回答）核心就是它，是现在做 Agent 的主力库。

2.langchain-openai LangChain 对接兼容 OpenAI 格式接口大模型的包。不光是原生 OpenAI，DeepSeek、豆包等很多国内模型只要兼容 OpenAI 调用格式，都能用这个包来调用。

3.python-dotenv 读取 .env 文件。把密钥、地址这些敏感配置放到单独的 .env，不要硬写在代码里，避免泄露。
```



# 执行命令开启本地AI接口服务

# functionTools文件夹是工具包
# 运行demo_api.py 启动接口

```bash
uvicorn demo_api:app
```

接口文档预览：http://127.0.0.1:8000/redoc


# 终端CD到VUE项目目录，启动vue项目

```bash
npm install  
npm run dev
```