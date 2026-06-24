部署方式（二选一）
=============

方式一：用 Render 部署到公网（推荐，永久在线）
-----------------------------------
1. 打开 https://render.com 注册账号（GitHub 登录最快）
2. 点 "New +" → "Web Service"
3. 连接你的 GitHub/GitLab 仓库，或选择 "Deploy from a Git URL"
4. Render 会自动检测到 render.yaml，点 "Apply" 即可
5. 等待 2-3 分钟部署完成，会得到一个 https://your-app.onrender.com 链接
6. 把这个链接发给任何人就能访问了

方式二：用 ngrok 临时共享（最快，适合测试）
-----------------------------------
1. 下载 https://ngrok.com/download
2. 解压后得到 ngrok.exe
3. 在本机命令行运行：ngrok http 5000
4. 会显示一个 https://xxxx.ngrok-free.app 的公网链接
5. 把这个链接发给别人，在你电脑开着的时候都可以访问
   （注意：免费版 ngrok 每次重启会换地址）

本地运行
-------
pip install -r requirements.txt
python app.py
浏览器打开 http://localhost:5000

管理后台：http://localhost:5000/admin

修改记录
-------
- 新增：自动保存功能（编辑页面/案例时停止输入 1.5 秒后自动保存）
- 新增：保存状态提示（显示"自动保存中…" / "已保存" / "保存失败"）
- 优化：支持通过环境变量配置数据库和密钥，方便部署到云端
- 新增：Procfile + render.yaml，支持一键部署到 Render
