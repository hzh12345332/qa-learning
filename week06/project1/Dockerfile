FROM python:3.12-slim

WORKDIR /app

# 依赖层：只有 requirements.txt 变了才重装
COPY requirements.txt .
RUN pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple --no-cache-dir

# 代码层：改测试只从这层开始重建
COPY . .

CMD ["python", "-m", "pytest"]