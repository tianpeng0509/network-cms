from flask import Flask, render_template, request, jsonify, redirect, url_for, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.utils import secure_filename
import json, os

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
db_url = os.environ.get('DATABASE_URL', 'sqlite:///network_cms_v3.db')
if db_url.startswith('postgres://'):
    db_url = db_url.replace('postgres://', 'postgresql://', 1)
app.config['SQLALCHEMY_DATABASE_URI'] = db_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'svg', 'webp', 'zip', 'rar', 'gz', 'exe', 'msi', 'pdf', 'doc', 'docx'}
db = SQLAlchemy(app)
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(name):
    return '.' in name and name.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


class NavItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    url = db.Column(db.String(200), nullable=False)
    sort_order = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    page_id = db.Column(db.Integer, db.ForeignKey('page.id'), nullable=True)


class Page(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, default='')
    layout = db.Column(db.String(50), default='single')
    is_homepage = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    nav_items = db.relationship('NavItem', backref='page', lazy=True)


class Case(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    summary = db.Column(db.Text, default='')
    content = db.Column(db.Text, default='')
    category = db.Column(db.String(20), default='case')
    vendor = db.Column(db.String(50), default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


def seed_data():
    if NavItem.query.first():
        return
    home_page = Page(title='首页', content='<h2>企业网络运维知识库</h2><p>本站汇集华为、华三、锐捷、思科等主流网络设备厂商的常用技术、企业运行案例及常见故障解决方案，助力网络工程师高效运维。</p>', is_homepage=True)
    db.session.add(home_page)
    db.session.flush()

    pages_data = [
        {
            'title': '华为',
            'content': '''<h2>华为常用技术</h2>
<ul>
<li><strong>VRP (Versatile Routing Platform)</strong> — 华为通用路由平台，统一网络操作系统</li>
<li><strong>CSS/iStack</strong> — 集群交换机堆叠技术，实现多台设备单一管理</li>
<li><strong>M-LAG</strong> — 跨设备链路聚合，实现双活网关</li>
<li><strong>NGFW</strong> — 下一代防火墙，应用识别与入侵防御</li>
<li><strong>SDN/Agile Controller</strong> — 软件定义网络控制器</li>
</ul>
<h2>企业常见案例</h2>
<h3>案例一：M-LAG双活网关部署</h3>
<p>某数据中心采用两台CE12800部署M-LAG，实现服务器双归接入。配置 peer-link 和 keepalive 链路，采用 DFS Group 组 between-device 转发，故障切换时间小于50ms。</p>
<h3>案例二：iStack堆叠扩容</h3>
<p>园区网络接入层原有4台S5735堆叠，因终端扩容需增加2台。采用iStack技术，新设备配置堆叠口后自动同步配置，业务零中断。</p>
<h2>常见故障及解决方案</h2>
<h3>VRRP主备切换异常</h3>
<p><strong>现象：</strong>主备网关频繁切换<br><strong>排查：</strong>检查VRRP Advertisement间隔与抢占延时<br><strong>解决：</strong>调整抢占延时为30秒，配置BFD for VRRP快速检测</p>
<h3>OSPF邻居Flapping</h3>
<p><strong>现象：</strong>OSPF邻居在Full/Down间抖动<br><strong>排查：</strong>查看接口错包计数发现CRC错误<br><strong>解决：</strong>更换光模块/光纤，配置ospf timer hello 15</p>''',
        },
        {
            'title': '华三',
            'content': '''<h2>华三常用技术</h2>
<ul>
<li><strong>Comware</strong> — 华三统一网络操作系统平台</li>
<li><strong>IRF (Intelligent Resilient Framework)</strong> — 智能弹性架构堆叠技术</li>
<li><strong>MDC (Multitenant Device Context)</strong> — 多租户设备虚拟化</li>
<li><strong>SecPath</strong> — 安全产品系列，包括防火墙/IPS</li>
<li><strong>EIA (EAD Identity Assistant)</strong> — 终端准入控制</li>
</ul>
<h2>企业常见案例</h2>
<h3>案例一：IRF堆叠部署</h3>
<p>某高校校园网核心采用两台S12500部署IRF，跨设备链路聚合上联出口路由器。IRF MAD检测采用BFD+多Active检测，确保堆叠分裂时快速切换。</p>
<h3>案例二：策略路由引流</h3>
<p>企业出口部署两台SecPath防火墙，通过策略路由将不同业务流量分发到不同ISP链路，实现带宽利用最大化。PBR基于应用协议五元组匹配。</p>
<h2>常见故障及解决方案</h2>
<h3>IRF堆叠分裂</h3>
<p><strong>现象：</strong>堆叠成员设备脱离导致网络中断<br><strong>排查：</strong>检查IRF端口光模块状态、堆叠线缆<br><strong>解决：</strong>启用MAD检测，配置恢复优先级，修复IRF端口链路</p>
<h3>802.1X认证失败</h3>
<p><strong>现象：</strong>终端无法通过802.1X接入网络<br><strong>排查：</strong>检查RADIUS服务器可达性、EAP报文交互<br><strong>解决：</strong>调整dot1x timer参数，检查证书有效性</p>''',
        },
        {
            'title': '锐捷',
            'content': '''<h2>锐捷常用技术</h2>
<ul>
<li><strong>RGOS</strong> — 锐捷网络操作系统</li>
<li><strong>VSU (Virtual Switching Unit)</strong> — 虚拟交换单元堆叠技术</li>
<li><strong>MAP (Media Access Point)</strong> — 智分无线AP方案</li>
<li><strong>极简网络</strong> — 园区网零配置开局方案</li>
<li><strong>SDN控制器</strong> — RG-Controller统一管理平台</li>
</ul>
<h2>企业常见案例</h2>
<h3>案例一：VSU堆叠升级</h3>
<p>某企业核心两台RG-S8612部署VSU，需升级RGOS版本。采用逐台升级方式，先升级备设备后主备倒换，业务中断小于1秒。</p>
<h3>案例二：智分AP无线覆盖</h3>
<p>办公楼部署RG-AP720-I智分AP，配合RG-WS系列无线控制器实现无缝漫游。终端漫游切换延迟小于50ms，支持每AP 256用户并发。</p>
<h2>常见故障及解决方案</h2>
<h3>DHCP地址池耗尽</h3>
<p><strong>现象：</strong>新终端无法获取IP地址<br><strong>排查：</strong>检查DHCP地址池利用率、租期设置<br><strong>解决：</strong>扩大地址池范围，调整租期为1小时，配置DHCP Snooping防私设</p>
<h3>PoE供电故障</h3>
<p><strong>现象：</strong>AP/摄像头频繁重启<br><strong>排查：</strong>检查PoE功率预算、线缆质量<br><strong>解决：</strong>增加PoE注入器，更换超五类以上网线，配置优先级供电</p>''',
        },
        {
            'title': '思科',
            'content': '''<h2>思科常用技术</h2>
<ul>
<li><strong>IOS-XE</strong> — 思科下一代网络操作系统（Linux内核）</li>
<li><strong>VPC (Virtual PortChannel)</strong> — 跨设备链路聚合技术</li>
<li><strong>FHRP (First Hop Redundancy Protocol)</strong> — HSRP/VRRP/GLBP网关冗余</li>
<li><strong>ACI (Application Centric Infrastructure)</strong> — 以应用为中心的数据中心SDN</li>
<li><strong>TrustSec</strong> — 基于SGT的安全组标签访问控制</li>
</ul>
<h2>企业常见案例</h2>
<h3>案例一：VPC数据中心部署</h3>
<p>数据中心采用Nexus 9000系列部署VPC，服务器双归接入两台VPC Peer设备。Peer keepalive采用mgmt0接口独立链路，Peer link承载控制平面流量。</p>
<h3>案例二：HSRP网关冗余</h3>
<p>企业核心层部署两台Catalyst 9500运行HSRP，配置preempt延迟300秒防止链路抖动导致主备频繁切换。上行通过EtherChannel聚合到出口路由器。</p>
<h2>常见故障及解决方案</h2>
<h3>EtherChannel负载不均</h3>
<p><strong>现象：</strong>部分链路利用率高而其他链路空载<br><strong>排查：</strong>检查负载均衡算法（src-dst-ip/src-dst-mac）<br><strong>解决：</strong>改为src-dst-ip混合哈希，确保流量均匀分布</p>
<h3>NAT配置冲突</h3>
<p><strong>现象：</strong>部分用户无法访问公网<br><strong>排查：</strong>检查NAT pool地址重叠、ACL匹配顺序<br><strong>解决：</strong>调整NAT规则顺序，使用route-map精细化匹配</p>''',
        },
        {
            'title': '工具下载',
            'content': '''<h2>推荐网络运维工具</h2>
<table class="tool-table">
<thead><tr><th>工具名称</th><th>用途</th><th>类型</th></tr></thead>
<tbody>
<tr><td><a href="https://www.wireshark.org/download.html" target="_blank"><strong>Wireshark</strong></a></td><td>数据包捕获与分析</td><td>开源免费</td></tr>
<tr><td><a href="https://www.vandyke.com/download/securecrt/" target="_blank"><strong>SecureCRT</strong></a></td><td>终端仿真/SSH客户端</td><td>商业软件</td></tr>
<tr><td><a href="https://www.solarwinds.com/network-performance-monitor" target="_blank"><strong>SolarWinds</strong></a></td><td>网络监控与性能管理</td><td>商业软件</td></tr>
<tr><td><a href="https://www.paessler.com/prtg" target="_blank"><strong>PRTG</strong></a></td><td>全栈监控（SNMP/流）</td><td>免费版可用</td></tr>
<tr><td><a href="https://www.gns3.com/software/download" target="_blank"><strong>GNS3</strong></a></td><td>网络模拟仿真平台</td><td>开源免费</td></tr>
<tr><td><a href="https://www.eve-ng.net/download/" target="_blank"><strong>EVE-NG</strong></a></td><td>企业级网络模拟环境</td><td>社区版免费</td></tr>
<tr><td><a href="https://iperf.fr/iperf-download.php" target="_blank"><strong>iperf3</strong></a></td><td>网络带宽性能测试</td><td>开源免费</td></tr>
<tr><td><a href="https://github.com/netbox-community/netbox" target="_blank"><strong>NetBox</strong></a></td><td>IP地址与DCIM管理</td><td>开源免费</td></tr>
</tbody>
</table>
<h2>常用工具链</h2>
<h3>日常巡检工具</h3>
<p>SolarWinds Orion / PRTG — 自动发现拓扑、监控链路利用率、告警推送</p>
<h3>故障排查组合</h3>
<p>Wireshark + iperf3 + mtr — 抓包分析、带宽测试、路由路径追踪</p>
<h3>配置管理工具</h3>
<p>Oxidized / RANCID — 网络设备配置自动备份与版本管理</p>
<h3>模拟测试环境</h3>
<p>GNS3 + EVE-NG — 搭建虚拟网络环境验证配置变更</p>''',
        },
    ]

    nav_items_data = [
        {'title': '首页', 'url': '/', 'page': home_page, 'order': 0},
    ]

    for i, pd in enumerate(pages_data):
        page = Page(title=pd['title'], content=pd['content'], layout='single')
        db.session.add(page)
        db.session.flush()
        nav_items_data.append({'title': pd['title'], 'url': '/page/' + str(page.id), 'page': page, 'order': i + 1})

    for nd in nav_items_data:
        nav = NavItem(title=nd['title'], url=nd['url'], sort_order=nd['order'], page_id=nd['page'].id)
        db.session.add(nav)

    cases = [
        Case(title='华为CE12800 M-LAG双活网关故障', category='case', vendor='华为',
             summary='M-LAG peer-link链路中断导致双活网关流量黑洞。',
             content='<h3>故障现象</h3><p>M-LAG两台CE12800之间peer-link光纤中断，备设备上的网关流量无法转发。</p><h3>排查过程</h3><p>1. 检查peer-link接口状态为down<br>2. keepalive链路正常，MAD检测触发<br>3. 备设备进入Recovery状态，禁用业务端口</p><h3>根因分析</h3><p>peer-link光纤因施工被挖断，MAD检测正确触发但业务恢复需人工介入。</p><h3>解决方案</h3><p>修复光纤链路后，在备设备执行<code>undo m-lag mad</code>恢复转发。</p>'),
        Case(title='华为S5735 iStack堆叠成员离线', category='fault', vendor='华为',
             summary='堆叠成员设备异常离线导致业务中断。',
             content='<h3>故障现象</h3><p>iStack四台成员中一台离线，剩余三台重新选举Master后部分端口转发异常。</p><h3>排查过程</h3><p>1. 检查离线设备堆叠口光模块故障<br>2. 查看主设备日志发现堆叠超时<br>3. 原Master优先级未配置导致重新选举</p><h3>解决方案</h3><p>更换故障光模块，配置Master优先级为255固定主设备。</p>'),
        Case(title='华三IRF堆叠MAD检测误触发', category='fault', vendor='华三',
             summary='BFD MAD因链路抖动误检测导致堆叠分裂。',
             content='<h3>故障现象</h3><p>两台S12500 IRF堆叠频繁处于Recovery状态，每次持续30秒后恢复。</p><h3>排查过程</h3><p>1. 检查MAD检测配置，BFD检测间隔50ms<br>2. 发现BFD会话因中间链路拥塞偶发超时<br>3. MAD检测灵敏度设置过高</p><h3>解决方案</h3><p>调整BFD检测间隔为200ms，乘数为5，降低MAD误检测概率。</p>'),
        Case(title='华三SecPath防火墙吞吐性能瓶颈', category='case', vendor='华三',
             summary='出口防火墙在高流量时段出现丢包。',
             content='<h3>故障现象</h3><p>业务高峰期出口防火墙CPU飙升至95%，出现丢包现象。</p><h3>排查过程</h3><p>1. 查看防火墙session表项超过规格80%<br>2. 开启攻击防范检查未发现异常<br>3. 分析流量构成发现P2P下载占用大量连接</p><h3>解决方案</h3><p>配置QoS限速P2P流量，启用快速转发模式，规划防火墙集群扩容。</p>'),
        Case(title='锐捷VSU堆叠版本升级回退', category='case', vendor='锐捷',
             summary='VSU堆叠在线升级失败后回退到旧版本。',
             content='<h3>案例背景</h3><p>两台RG-S8612 VSU堆叠需从RGOS 10.4升级到11.0。</p><h3>升级过程</h3><p>1. 备设备升级成功，主备倒换后新主设备运行11.0<br>2. 原主设备升级后无法启动，版本不兼容<br>3. 触发自动回退机制恢复到10.4</p><h3>经验总结</h3><p>VSU跨大版本升级需注意中间版本过渡，先查阅版本兼容性矩阵。</p>'),
        Case(title='锐捷智分AP频繁离线', category='fault', vendor='锐捷',
             summary='AP与无线控制器间CAPWAP隧道不稳定。',
             content='<h3>故障现象</h3><p>办公区20台RG-AP720频繁在Online/Offline间切换。</p><h3>排查过程</h3><p>1. 检查AP与AC间网络延迟在5-50ms波动<br>2. CAPWAP控制报文超时导致AP重启隧道<br>3. 中间传输网络存在广播风暴</p><h3>解决方案</h3><p>优化接入层STP配置，划分AP专用管理VLAN，调整CAPWAP超时时间为45秒。</p>'),
        Case(title='思科Nexus VPC Peer-link一致性检查失败', category='fault', vendor='思科',
             summary='VPC域因配置不一致进入Suspended状态。',
             content='<h3>故障现象</h3><p>Nexus 9000 VPC Peer两端Type-1配置不一致，VPC成员端口全部Suspended。</p><h3>排查过程</h3><p>1. 检查两端VPC配置发现MTU值不匹配<br>2. VPC一致性检查自动挂起成员口<br>3. 修正MTU配置后VPC自动恢复</p><h3>解决方案</h3><p>确保VPC peer两端所有相关接口配置完全一致，使用<code>show vpc consistency-parameters</code>验证。</p>'),
        Case(title='思科Catalyst HSRP主备频繁切换', category='case', vendor='思科',
             summary='HSRP主网关因上行链路抖动频繁让位。',
             content='<h3>故障现象</h3><p>HSRP Active网关每隔10-15分钟切换一次，影响终端网关稳定性。</p><h3>排查过程</h3><p>1. 检查HSRP定时器使用默认值1秒/3秒<br>2. 上行接口存在微量丢包导致track对象抖动<br>3. 未配置抢占延迟</p><h3>解决方案</h3><p>配置standby preempt delay minimum 300，上行接口部署IP SLA联动track。</p>'),
    ]
    db.session.add_all(cases)
    db.session.commit()

def migrate():
    try:
        with db.engine.connect() as conn:
            result = conn.execute(db.text("PRAGMA table_info('case')"))
            cols = [row[1] for row in result.fetchall()]
            if 'vendor' not in cols:
                conn.execute(db.text("ALTER TABLE 'case' ADD COLUMN vendor VARCHAR(50) DEFAULT ''"))
                conn.commit()
    except:
        pass

with app.app_context():
    db.create_all()
    migrate()
    seed_data()


@app.route('/')
def index():
    nav_items = NavItem.query.filter_by(is_active=True).order_by(NavItem.sort_order).all()
    home_page = Page.query.filter_by(is_homepage=True).first()
    vendors = ['华为', '华三', '锐捷', '思科']
    vendor_cases = {}
    for v in vendors:
        vendor_cases[v] = Case.query.filter_by(vendor=v).order_by(Case.created_at.desc()).all()
    return render_template('index.html', nav_items=nav_items, home_page=home_page, vendor_cases=vendor_cases, vendors=vendors)


@app.route('/page/<int:page_id>')
def view_page(page_id):
    nav_items = NavItem.query.filter_by(is_active=True).order_by(NavItem.sort_order).all()
    page = Page.query.get_or_404(page_id)
    return render_template('page.html', nav_items=nav_items, page=page)


@app.route('/admin')
def admin():
    nav_items = NavItem.query.order_by(NavItem.sort_order).all()
    pages = Page.query.all()
    all_cases = Case.query.all()
    return render_template('admin.html', nav_items=nav_items, pages=pages, all_cases=all_cases)


@app.route('/admin/nav/add', methods=['POST'])
def add_nav():
    data = request.get_json()
    max_order = db.session.query(db.func.max(NavItem.sort_order)).scalar() or 0
    page_id = data.get('page_id')
    if not page_id:
        new_page = Page(title=data['title'], content='<h2>' + data['title'] + '</h2><p>编辑此处内容...</p>')
        db.session.add(new_page)
        db.session.flush()
        page_id = new_page.id
    nav = NavItem(title=data['title'], url=data.get('url', '/page/' + str(page_id)), sort_order=max_order + 1, page_id=page_id)
    db.session.add(nav)
    db.session.commit()
    return jsonify({'success': True, 'id': nav.id})


@app.route('/admin/nav/update/<int:id>', methods=['POST'])
def update_nav(id):
    nav = NavItem.query.get_or_404(id)
    data = request.get_json()
    nav.title = data.get('title', nav.title)
    nav.url = data.get('url', nav.url)
    nav.sort_order = data.get('sort_order', nav.sort_order)
    db.session.commit()
    return jsonify({'success': True})


@app.route('/admin/nav/delete/<int:id>', methods=['DELETE'])
def delete_nav(id):
    nav = NavItem.query.get_or_404(id)
    db.session.delete(nav)
    db.session.commit()
    return jsonify({'success': True})


@app.route('/admin/nav/reorder', methods=['POST'])
def reorder_nav():
    data = request.get_json()
    for item in data['items']:
        nav = NavItem.query.get(item['id'])
        if nav:
            nav.sort_order = item['order']
    db.session.commit()
    return jsonify({'success': True})


@app.route('/admin/page/save/<int:id>', methods=['POST'])
def save_page(id):
    page = Page.query.get_or_404(id)
    data = request.get_json()
    page.title = data.get('title', page.title)
    page.content = data.get('content', page.content)
    page.layout = data.get('layout', page.layout)
    db.session.commit()
    return jsonify({'success': True})


@app.route('/admin/page/create', methods=['POST'])
def create_page():
    data = request.get_json()
    page = Page(title=data['title'], content='<h2>' + data['title'] + '</h2><p>编辑此处内容...</p>', layout=data.get('layout', 'single'))
    db.session.add(page)
    db.session.commit()
    return jsonify({'success': True, 'id': page.id})


@app.route('/admin/page/delete/<int:id>', methods=['DELETE'])
def delete_page(id):
    page = Page.query.get_or_404(id)
    NavItem.query.filter_by(page_id=id).delete()
    db.session.delete(page)
    db.session.commit()
    return jsonify({'success': True})


@app.route('/admin/case/add', methods=['POST'])
def add_case():
    data = request.get_json()
    case = Case(title=data['title'], summary=data.get('summary', ''), content=data.get('content', ''), category=data.get('category', 'case'), vendor=data.get('vendor', ''))
    db.session.add(case)
    db.session.commit()
    return jsonify({'success': True, 'id': case.id})


@app.route('/admin/case/get/<int:id>')
def get_case(id):
    case = Case.query.get_or_404(id)
    return jsonify({'id': case.id, 'title': case.title, 'summary': case.summary, 'content': case.content, 'category': case.category, 'vendor': case.vendor})


@app.route('/admin/case/update/<int:id>', methods=['POST'])
def update_case(id):
    case = Case.query.get_or_404(id)
    data = request.get_json()
    case.title = data.get('title', case.title)
    case.summary = data.get('summary', case.summary)
    case.content = data.get('content', case.content)
    case.category = data.get('category', case.category)
    case.vendor = data.get('vendor', case.vendor)
    db.session.commit()
    return jsonify({'success': True})


@app.route('/admin/case/delete/<int:id>', methods=['DELETE'])
def delete_case(id):
    case = Case.query.get_or_404(id)
    db.session.delete(case)
    db.session.commit()
    return jsonify({'success': True})


@app.route('/admin/upload/image', methods=['POST'])
def upload_image():
    if 'file' not in request.files:
        return jsonify({'success': False, 'error': '未选择文件'})
    f = request.files['file']
    if not f.filename:
        return jsonify({'success': False, 'error': '空文件名'})
    if not allowed_file(f.filename):
        return jsonify({'success': False, 'error': '不支持的文件类型'})
    name = secure_filename(f.filename)
    name = str(int(datetime.utcnow().timestamp() * 1000)) + '_' + name
    path = os.path.join(app.config['UPLOAD_FOLDER'], name)
    f.save(path)
    url = '/static/uploads/' + name
    return jsonify({'success': True, 'url': url})

@app.route('/admin/upload/file', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'success': False, 'error': '未选择文件'})
    f = request.files['file']
    if not f.filename:
        return jsonify({'success': False, 'error': '空文件名'})
    name = secure_filename(f.filename)
    name = str(int(datetime.utcnow().timestamp() * 1000)) + '_' + name
    path = os.path.join(app.config['UPLOAD_FOLDER'], name)
    f.save(path)
    url = '/static/uploads/' + name
    return jsonify({'success': True, 'url': url, 'filename': f.filename})


if __name__ == '__main__':
    debug_mode = os.environ.get('FLASK_DEBUG', '1') == '1'
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=debug_mode, host='0.0.0.0', port=port)
