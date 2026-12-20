# Far Craft Atlas — Regional Industry AI Phase-1 Vertical Slice

可公开浏览源码、可本地复跑的 ClawHunt #1724 投标原型。**全部业务记录和素材均为 synthetic/anonymized**；不是生产系统，不调用商业模型，不含真实客户、患者、员工或工厂秘密。

## 一键启动

前置：Python 3.11+；只有重新生成样片才需要带 `libflite`/`libx264` 的 ffmpeg（以及验证用 ffprobe）在 `PATH`，仓库已保留 `ip/output/sample.mp4`。

- **Windows：** 双击 `start_windows.bat`，或在仓库目录执行 `start_windows.bat`。脚本创建 `.venv`、安装唯一依赖 PyYAML、生成三语页面并启动服务。
- **POSIX：** 执行 `sh start_posix.sh`。

打开 <http://127.0.0.1:8000>。停止：Ctrl+C。手工等价命令、虚拟环境和受信局域网参数见 `docs/deployment.md`；无需 Node、数据库或密钥。

## 30 秒验收路径

1. **AI Creative Workstation**：点击生成，获得文字/授权参考图标签概念、风格/配色、2 个系列扩展与 2 个材质预览；结果是 `local-deterministic-demo-v1`，明确 `commercial_model_called=false`。
2. **Pattern Resource Library**：登记合成文本/标签素材并检索；`authorization_source` 和 `usage_scope` 为强制字段，缺任一个返回 HTTP 422。
3. **Manufacturability Gate**：选择 C002/C003/C006/C008 查看不可制造的具体原因和修改建议；再点击工艺师复核，产生真实 review 状态记录。
4. **Pre-sale Ordering + Factory Dispatch**：下单后点 Complete happy path，依次生成工单、派工、质检、发货与四类分成流水；也可实际执行退款、争议、复检。
5. **Enterprise AI**：切换 jewelry / hardwood；同一服务代码执行知识检索、带证据 agent 计划及自动化 workflow。
6. **Growth + IP**：打开英/中/西静态页面并提交询盘到 CRM；播放原创 Farsight/Farsound 合成样片。

## 一条命令运行全部测试

```sh
# Windows: py -3 scripts/verify.py
# POSIX:   python3 scripts/verify.py
python3 scripts/verify.py
```

也可直接运行 `py -3 -m unittest discover -s tests -v`（POSIX 用 `python3`）。测试覆盖授权正/负例、确定性创意、10/10 工艺夹具、四层核心逻辑、完整 C2M、退款/争议、分成取整、双行业、SEO/三语生成、询盘 CRM、文档/API 一致性、合规扫描，以及**真实回环 HTTP 服务**上的四条主流程。

生成器可独立复跑：

```sh
python3 scripts/generate_sites.py
python3 scripts/generate_ip_sample.py
```

服务启动后，在另一终端做黑盒 smoke test：

```sh
python3 scripts/smoke_test.py --base http://127.0.0.1:8000
```

## 确定性规则与金额

- `config/craft_rules.yaml` 是非程序员可编辑的工艺规则/设备能力；`data/manufacturing_cases.json` 含 10 个输入与手工预期，4 个明确不可制造反例。AI 初判与 craft review 分层，不用“AI”掩盖规则。
- 订单唯一主路径：`ORDER_PLACED → CRAFT_WORK_ORDER → DISPATCHED → QUALITY_CONTROL → SHIPPED → REVENUE_SHARED`；跳步/重复拒绝。争议可进入退款或复检。
- 金额仅用整数分；默认 artisan/platform/IP/enterprise 为 55/15/10/20%，最大余数法保证每分对账。
- 三种共创交易模式：co_design、limited_edition、licensed_collection；限量订单带 edition_number、edition_size、collection/provenance 档案。

## 原创 IP 和增长交付

`scripts/generate_ip_sample.py` 可复跑 script → storyboard → character assets → AI footage（本地几何渲染，明确 synthetic/demo）→ flite voiceover → subtitles → content review → final cut。输出真实 H.264/AAC/mov_text MP4、WAV、SRT、JSON 记录和 SVG 原件；不访问外部服务。设计手册、授权合同模板及珠宝/鞋服/木雕/文创质量规范位于 `docs/`。

`scripts/generate_sites.py` 从 YAML 生成 en、zh-CN、es 静态页面，每页有 title、description、OG、canonical、hreflang 和真实询盘表单。CRM 状态为 new → contacted → qualified → proposal → closed。

## 目录

```text
app/                 授权、创意、工艺、订单、企业、CRM、HTTP 路由
web/                 原生 HTML/CSS/JS 四主流程工作台
config/              工艺设备、双行业、三语站点 YAML
data/                10 个制造夹具与完整一企一档样例
scripts/             启动辅助、站点/IP 生成、验证、HTTP smoke
tests/               unittest 单元、集成与真实 HTTP 测试
docs/                API、部署、FDE、IP、授权、质量、合规、验证记录
growth/sites/        已生成的三语静态页面
ip/assets/           原创 SVG；ip/output/ 为可复跑样片和各阶段记录
run.py               Python 标准库 ThreadingHTTPServer
```

## 边界与未完成项

- 服务数据在内存，重启重置新增素材、订单和 CRM；这是透明 demo 范围，不声称持久化、生产鉴权、支付/物流/工厂真实集成或高并发能力。
- 本仓库没有浏览器自动化工具验证；`tests/test_http.py` 和 smoke 脚本验证 HTTP API、HTML/JS/CSS、静态页面与 MP4，**不等于人工浏览器点击或视觉回归**。
- 合规自动扫描不是法律审计。传统守护仅作远视/远听文化灵感，不声明任何传统原型或宗教场所名称为独占权利。详见 `docs/compliance.md`。
- API 详情见 `docs/api.md`；每条可执行路由均有文档一致性测试。实际命令与结果见 `docs/verification.md`。
