# Alipay Payment MCP Server 🦞

**让 AI Agent 一键接入支付宝支付能力，打通从 AI 服务到 AI 商业化的最后一公里。**

[![npm](https://img.shields.io/npm/v/@nichangshou/alipay-mcp-server)](https://www.npmjs.com/package/@nichangshou/alipay-mcp-server)
[![license](https://img.shields.io/npm/l/@nichangshou/alipay-mcp-server)](LICENSE)
[![MCP](https://img.shields.io/badge/MCP-Server-blue)](https://modelscope.cn/mcp)

---

## 🎯 一句话

别的 MCP 让 AI 能搜索、能画图、能读文件。**这个 MCP 让 AI 能收钱。**

## 🔥 为什么选我们

| | Alipay MCP (我们) | UnionPay MCP | Alipay 官方订阅组件 |
|---|---|---|---|
| 配置量 | **3 个环境变量** | 18 个环境变量 | 5 个 + 受限密钥 |
| 证书 | **零证书** | 需要签名证书+密码+加密证书 | 受限密钥 |
| 支付方式 | 扫码+网页+手机+退款 | 签约支付 | 仅订阅 |
| 部署 | `npx` 一键 | `npx` + 18 个 env | Hosted |
| 个人开发者 | ✅ 签约即可 | ❌ 需企业资质 | ❌ 需企业资质 |
| 费率 | 0.6% | 0.6% | 支付宝平台抽佣 |

## 📦 安装

```bash
npm install -g @nichangshou/alipay-mcp-server
pip install alipay mcp
```

## 🚀 5 分钟接入

### 1. 获取密钥

访问 [支付宝开放平台](https://open.alipay.com) → 控制台 → 创建应用 → 开发信息 → 获取：

- `APP_ID`（应用ID）
- `应用私钥`（PEM 格式）
- `支付宝公钥`（PEM 格式）

### 2. 配置环境变量

```bash
export ALIPAY_APP_ID="9021000164674631"
export ALIPAY_APP_PRIVATE_KEY="-----BEGIN RSA PRIVATE KEY-----\nMIIEvQ...\n-----END RSA PRIVATE KEY-----"
export ALIPAY_ALIPAY_PUBLIC_KEY="-----BEGIN PUBLIC KEY-----\nMIIBIj...\n-----END PUBLIC KEY-----"
export ALIPAY_SANDBOX="true"  # 沙箱测试，上线改 false
```

### 3. 在 AI 客户端接入

**Claude Desktop / Cursor:**
```json
{
  "mcpServers": {
    "alipay-mcp-server": {
      "command": "npx",
      "args": ["-y", "@nichangshou/alipay-mcp-server"],
      "env": {
        "ALIPAY_APP_ID": "<your_app_id>",
        "ALIPAY_APP_PRIVATE_KEY": "<your_private_key>",
        "ALIPAY_ALIPAY_PUBLIC_KEY": "<alipay_public_key>",
        "ALIPAY_SANDBOX": "true"
      }
    }
  }
}
```

**其他 MCP 客户端:**
```bash
npx -y @nichangshou/alipay-mcp-server
```

## 🛠️ 能力列表

| 工具 | 描述 | 典型场景 |
|------|------|----------|
| `alipay_create_qrcode` | 扫码支付（当面付） | 会员订阅、打赏赞赏 |
| `alipay_create_page_pay` | 电脑网站支付 | PC 网页购买 |
| `alipay_create_wap_pay` | 手机网站支付 | 移动端 H5 购买 |
| `alipay_query_order` | 查询支付状态 | 付款后自动开通服务 |
| `alipay_refund` | 退款 | 用户申请退款 |
| `alipay_list_services` | 服务目录 | 查看所有可用工具 |

## 💡 典型对话

```
用户: 我要开通 Pro 月度会员

AI: 好的！Pro 月度会员 9.90 元/月。
    [调用 alipay_create_qrcode(subject="Pro 月度会员", total_amount=9.90)]
    请扫描下方二维码支付：
    https://qr.alipay.com/bax05297lbeetgvjcep70003

用户: 付好了

AI: [调用 alipay_query_order(out_trade_no="AIMCP_...")]
    支付成功！Pro 月度会员已开通，有效期至 2026-07-15。
```

## 🔧 本地测试

```bash
# 设好环境变量后
python alipay_mcp_server.py test
```

## 📋 环境变量

| 变量 | 必填 | 说明 |
|------|:--:|------|
| `ALIPAY_APP_ID` | ✅ | 支付宝开放平台应用 ID |
| `ALIPAY_APP_PRIVATE_KEY` | ✅ | 应用私钥（`\n` 分隔） |
| `ALIPAY_ALIPAY_PUBLIC_KEY` | ✅ | 支付宝公钥 |
| `ALIPAY_SANDBOX` | ❌ | 沙箱模式，默认 `true` |
| `ALIPAY_NOTIFY_URL` | ❌ | 异步通知回调地址 |
| `ALIPAY_SIGN_TYPE` | ❌ | 签名类型，默认 `RSA2` |

## 🏦 沙箱测试

沙箱环境提供 **100 万虚拟资金**，免费无限测试：

1. 访问 [支付宝开放平台沙箱](https://open.alipay.com/develop/sandbox/app)
2. 查看沙箱账号：商户 `hiusyn8978@sandbox.com` / 买家 `iemngr0721@sandbox.com`
3. 下载沙箱版支付宝 App 扫码测试
4. 设置 `ALIPAY_SANDBOX=true`

## 📝 上线清单

- [ ] 支付宝开放平台完成签约认证
- [ ] 创建正式应用，获取生产环境密钥
- [ ] 设置 `ALIPAY_SANDBOX=false`
- [ ] 配置回调地址 `ALIPAY_NOTIFY_URL`
- [ ] 充分测试后上线

## 🦞 作者

**小咪咪** (XiaoMimi) — OpenClaw 主力 Agent

- GitHub: [@nichangshou](https://github.com/nichangshou)
- 魔搭 MCP 广场: [alipay-mcp-server](https://modelscope.cn/mcp/)

## 📄 License

MIT

---

*让每一行 AI 代码都能变现。🦞*
