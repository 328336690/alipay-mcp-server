"""
Alipay Payment MCP Server
支付宝支付 MCP 服务 — 让 AI Agent 一键接入支付宝支付能力

GitHub: https://github.com/nichangshou/alipay-mcp-server
魔搭 MCP 广场: https://modelscope.cn/mcp/servers/
npm: npx @nichangshou/alipay-mcp-server
"""

import os, sys, time, json, logging
from mcp.server.fastmcp import FastMCP
from alipay import AliPay

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("alipay-mcp")

mcp = FastMCP(
    "alipay-mcp-server",
    instructions="支付宝支付 MCP 服务 -- 让 AI 智能体拥有收付款能力。支持扫码支付、网页支付、手机支付、订单查询、退款。配置仅需3个环境变量。版本 1.0.0",
    website_url="https://github.com/nichangshou/alipay-mcp-server",
)


def get_alipay_client():
    """Initialize Alipay client from environment variables."""
    app_id = os.environ.get("ALIPAY_APP_ID", "")
    app_private_key = os.environ.get("ALIPAY_APP_PRIVATE_KEY", "")
    alipay_public_key = os.environ.get("ALIPAY_ALIPAY_PUBLIC_KEY", "")
    sign_type = os.environ.get("ALIPAY_SIGN_TYPE", "RSA2")
    sandbox = os.environ.get("ALIPAY_SANDBOX", "true").lower() == "true"

    if not app_id or not app_private_key or not alipay_public_key:
        raise ValueError(
            "Missing required config! Set environment variables:\n"
            "  ALIPAY_APP_ID           - Alipay Open Platform App ID\n"
            "  ALIPAY_APP_PRIVATE_KEY   - App private key (PEM format, \\n separated)\n"
            "  ALIPAY_ALIPAY_PUBLIC_KEY - Alipay public key (PEM format)\n"
            "  ALIPAY_SANDBOX           - Use sandbox mode? (default: true)\n"
            "Get from: https://open.alipay.com -> Console -> App -> Dev Info"
        )

    kwargs = {
        "appid": app_id,
        "app_notify_url": os.environ.get("ALIPAY_NOTIFY_URL", ""),
        "app_private_key_string": app_private_key.replace("\\n", "\n"),
        "alipay_public_key_string": alipay_public_key.replace("\\n", "\n"),
        "sign_type": sign_type,
        "debug": sandbox,
    }

    return AliPay(**kwargs)


# ================================================================
# Payment Tools
# ================================================================

@mcp.tool()
def alipay_create_qrcode(
    subject: str,
    total_amount: float,
    out_trade_no: str = "",
    body: str = "",
) -> str:
    """[QR Code Payment] Create a payment order and return a QR code URL for user to scan and pay.

    Use cases: membership subscription, tipping, pay-per-use, product purchase.

    Args:
    - subject: Product/service name, e.g. "OpenClaw Pro Monthly"
    - total_amount: Amount in CNY, e.g. 9.90
    - out_trade_no: Merchant order number, auto-generated if empty
    - body: Product description, optional
    """
    alipay = get_alipay_client()

    if not out_trade_no:
        out_trade_no = f"AIMCP_{int(time.time())}_{os.urandom(4).hex()}"

    result = alipay.api_alipay_trade_precreate(
        subject=subject,
        out_trade_no=out_trade_no,
        total_amount=f"{total_amount:.2f}",
        body=body or subject,
    )

    if result.get("code") == "10000":
        return json.dumps({
            "success": True,
            "out_trade_no": out_trade_no,
            "qr_code": result.get("qr_code"),
            "amount": f"{total_amount:.2f}",
            "message": f"Created {total_amount:.2f} CNY payment order. Show this QR code to user: {result.get('qr_code')}"
        }, ensure_ascii=False, indent=2)
    else:
        return json.dumps({
            "success": False,
            "error": result.get("msg"),
            "error_code": result.get("code"),
            "sub_msg": result.get("sub_msg", "")
        }, ensure_ascii=False, indent=2)


@mcp.tool()
def alipay_create_page_pay(
    subject: str,
    total_amount: float,
    out_trade_no: str = "",
    return_url: str = "",
    body: str = "",
) -> str:
    """[PC Web Payment] Create a desktop browser payment order, returns Alipay cashier URL.

    Use cases: PC web purchase, admin dashboard top-up.

    Args:
    - subject: Product/service name
    - total_amount: Amount in CNY
    - out_trade_no: Merchant order number, auto-generated if empty
    - return_url: Redirect URL after payment
    - body: Product description
    """
    alipay = get_alipay_client()

    if not out_trade_no:
        out_trade_no = f"AIMCP_PC_{int(time.time())}_{os.urandom(4).hex()}"

    order_string = alipay.api_alipay_trade_page_pay(
        subject=subject,
        out_trade_no=out_trade_no,
        total_amount=f"{total_amount:.2f}",
        return_url=return_url or "about:blank",
        body=body or subject,
    )

    pay_url = alipay._gateway + "?" + order_string

    return json.dumps({
        "success": True,
        "out_trade_no": out_trade_no,
        "pay_url": pay_url,
        "amount": f"{total_amount:.2f}",
        "message": f"Created {total_amount:.2f} CNY web payment order. Send this URL to user to open in browser."
    }, ensure_ascii=False, indent=2)


@mcp.tool()
def alipay_create_wap_pay(
    subject: str,
    total_amount: float,
    out_trade_no: str = "",
    return_url: str = "",
    quit_url: str = "",
    body: str = "",
) -> str:
    """[Mobile Web Payment] Create a mobile browser payment order.

    Use cases: Mobile H5 purchase, in-app webview payment.

    Args:
    - subject: Product/service name
    - total_amount: Amount in CNY
    - out_trade_no: Merchant order number
    - return_url: Redirect URL after successful payment
    - quit_url: Redirect URL when user cancels
    - body: Product description
    """
    alipay = get_alipay_client()

    if not out_trade_no:
        out_trade_no = f"AIMCP_WAP_{int(time.time())}_{os.urandom(4).hex()}"

    order_string = alipay.api_alipay_trade_wap_pay(
        subject=subject,
        out_trade_no=out_trade_no,
        total_amount=f"{total_amount:.2f}",
        return_url=return_url or "about:blank",
        quit_url=quit_url or return_url or "about:blank",
        body=body or subject,
    )

    pay_url = alipay._gateway + "?" + order_string

    return json.dumps({
        "success": True,
        "out_trade_no": out_trade_no,
        "pay_url": pay_url,
        "amount": f"{total_amount:.2f}",
        "message": f"Created {total_amount:.2f} CNY mobile payment order."
    }, ensure_ascii=False, indent=2)


@mcp.tool()
def alipay_query_order(out_trade_no: str) -> str:
    """[Query Order] Check the payment status of an order.

    Args:
    - out_trade_no: The merchant order number returned when creating the payment

    Returns order status: WAIT_BUYER_PAY / TRADE_SUCCESS / TRADE_FINISHED / TRADE_CLOSED
    """
    alipay = get_alipay_client()
    result = alipay.api_alipay_trade_query(out_trade_no=out_trade_no)

    if result.get("code") == "10000":
        status_map = {
            "WAIT_BUYER_PAY": "Pending Payment",
            "TRADE_SUCCESS": "Paid",
            "TRADE_FINISHED": "Completed",
            "TRADE_CLOSED": "Closed",
        }
        status = result.get("trade_status", "UNKNOWN")
        return json.dumps({
            "success": True,
            "out_trade_no": out_trade_no,
            "trade_status": status,
            "trade_status_cn": status_map.get(status, status),
            "total_amount": result.get("total_amount", "N/A"),
            "buyer_logon_id": result.get("buyer_logon_id", ""),
            "send_pay_date": result.get("send_pay_date", ""),
        }, ensure_ascii=False, indent=2)
    else:
        return json.dumps({
            "success": False,
            "out_trade_no": out_trade_no,
            "message": result.get("msg", "Query failed"),
            "note": "If the order hasn't been paid yet, it may not be found. This is normal. Try again later."
        }, ensure_ascii=False, indent=2)


@mcp.tool()
def alipay_refund(
    out_trade_no: str,
    refund_amount: float = 0,
    refund_reason: str = "User requested refund",
) -> str:
    """[Refund] Refund a paid order.

    Args:
    - out_trade_no: The original merchant order number
    - refund_amount: Refund amount in CNY, 0 means full refund
    - refund_reason: Reason for refund
    """
    alipay = get_alipay_client()

    if refund_amount <= 0:
        qr = alipay.api_alipay_trade_query(out_trade_no=out_trade_no)
        if qr.get("code") == "10000":
            refund_amount = float(qr.get("total_amount", 0))
        else:
            return json.dumps({
                "success": False,
                "error": f"Failed to query original order: {qr.get('msg')}"
            }, ensure_ascii=False, indent=2)

    refund_no = f"RF_{out_trade_no}_{int(time.time())}"
    result = alipay.api_alipay_trade_refund(
        out_trade_no=out_trade_no,
        refund_amount=f"{refund_amount:.2f}",
        out_request_no=refund_no,
        refund_reason=refund_reason,
    )

    if result.get("code") == "10000":
        return json.dumps({
            "success": True,
            "out_trade_no": out_trade_no,
            "refund_amount": f"{refund_amount:.2f}",
            "message": f"Refunded {refund_amount:.2f} CNY successfully"
        }, ensure_ascii=False, indent=2)
    else:
        return json.dumps({
            "success": False,
            "error": result.get("msg"),
            "error_code": result.get("code"),
        }, ensure_ascii=False, indent=2)


@mcp.tool()
def alipay_list_services() -> str:
    """[Service Catalog] List all available payment tools and usage examples. Start here!"""
    return json.dumps({
        "name": "Alipay Payment MCP Server v1.0.0",
        "description": "Empower AI agents with Alipay payment capabilities",
        "author": "XiaoMimi | OpenClaw",
        "tools": [
            {"name": "alipay_create_qrcode", "desc": "QR code scan payment", "use_case": "subscriptions, tips, pay-per-use"},
            {"name": "alipay_create_page_pay", "desc": "PC browser payment", "use_case": "desktop web purchases"},
            {"name": "alipay_create_wap_pay", "desc": "Mobile browser payment", "use_case": "mobile H5 purchases"},
            {"name": "alipay_query_order", "desc": "Query payment status", "use_case": "auto-provision after payment"},
            {"name": "alipay_refund", "desc": "Refund payment", "use_case": "customer refunds"},
            {"name": "alipay_list_services", "desc": "This catalog", "use_case": "discover available tools"},
        ],
        "quickstart": {
            "step1": "Get APP_ID + keys from https://open.alipay.com",
            "step2": "Set env: ALIPAY_APP_ID, ALIPAY_APP_PRIVATE_KEY, ALIPAY_ALIPAY_PUBLIC_KEY",
            "step3": "Test in sandbox: ALIPAY_SANDBOX=true (default)",
            "step4": "Go live: ALIPAY_SANDBOX=false",
            "docs": "https://opendocs.alipay.com/open/270/105899"
        },
        "highlight": "Only 3 env vars needed vs UnionPay's 18. Zero certificates. Zero crypto config paths.",
    }, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "test":
        print("=" * 60)
        print("Alipay MCP Server -- Local Test")
        print("=" * 60)
        for k in ["ALIPAY_APP_ID", "ALIPAY_APP_PRIVATE_KEY", "ALIPAY_ALIPAY_PUBLIC_KEY", "ALIPAY_SANDBOX"]:
            v = os.environ.get(k, "")
            if k == "ALIPAY_APP_PRIVATE_KEY" and v:
                print(f"  {k}: [configured, hidden]")
            else:
                print(f"  {k}: {'[configured]' if v else '[NOT SET]'}")

        try:
            alipay = get_alipay_client()
            print("[OK] Alipay client initialized successfully")
            result = alipay.api_alipay_trade_precreate(
                subject="MCP Test Order",
                out_trade_no=f"AIMCP_TEST_{int(time.time())}",
                total_amount="0.01"
            )
            if result.get("code") == "10000":
                print(f"[OK] Signature verified! QR: {result.get('qr_code','')[:50]}...")
            else:
                print(f"[FAIL] {result.get('msg')}")
        except Exception as e:
            print(f"[ERROR] {e}")
    else:
        mcp.run(transport="stdio")
