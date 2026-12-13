# AI Agent环境准备

### 安装node、Python
### 根目录运行指令创建虚拟环境
虚拟环境是为了把python权限控制在这个项目下，防止污染全局。激活成功后终端会看到(.venv)  前缀。
```
python -m venv .venv
```
### 运行指令激活虚拟环境

```bash
.venv\Scripts\Activate.ps1
```

如果提示阻止脚本，就运行下方命令放行，之后再重新执行激活命令。

```bash
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 创建env文件
创建.env文件，填入密钥和模型地址，自行去模型官网申请。
```
LLM_API_KEY="你的模型密钥"
LLM_BASE_URL="https://api.deepseek.com"
LLM_MODEL="deepseek-flash"
```


### 安装agent依赖

```bash
pip install -r requirements.txt
```



# 执行命令开启本地AI接口服务，vue项目就可以联调了
启动服务后，本地接口文档预览：http://127.0.0.1:8000/redoc
```bash
uvicorn main:app
```

###  注意 目前更新python项目代码之后，需要重新启动服务，或者删除python-project/__pycache__缓存文件再重启服务