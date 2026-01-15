#!/usr/bin/env python3
"""完整的MCP测试脚本"""
import subprocess
import json
import sys
import time

def test_mcp_complete():
    """完整测试MCP服务"""
    print("🚀 启动MCP服务...")

    # 启动MCP服务
    cmd = ["uvx", "--from", ".", "predictive-maintenance-mcp"]
    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd="/Users/jiashuowang/MCPs/auto-mcp-upload/data/1145",
        text=True,
        bufsize=1
    )

    try:
        # 1. 初始化
        print("\n📤 发送初始化请求...")
        init_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {
                    "name": "test",
                    "version": "1.0"
                }
            }
        }

        proc.stdin.write(json.dumps(init_request) + "\n")
        proc.stdin.flush()

        # 读取初始化响应
        response = proc.stdout.readline()
        if not response:
            print("❌ 初始化失败：没有收到响应")
            return False

        init_result = json.loads(response)
        print(f"✅ 初始化成功")
        print(f"   服务器: {init_result.get('result', {}).get('serverInfo', {}).get('name', 'Unknown')}")
        print(f"   版本: {init_result.get('result', {}).get('serverInfo', {}).get('version', 'Unknown')}")

        # 2. 获取工具列表
        print("\n📤 发送工具列表请求...")
        tools_request = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list"
        }

        proc.stdin.write(json.dumps(tools_request) + "\n")
        proc.stdin.flush()

        # 读取工具列表响应
        response = proc.stdout.readline()
        if not response:
            print("❌ 获取工具列表失败：没有收到响应")
            return False

        tools_result = json.loads(response)
        if "result" not in tools_result or "tools" not in tools_result["result"]:
            print(f"❌ 响应格式错误: {response}")
            return False

        tools = tools_result["result"]["tools"]
        print(f"✅ 成功! 发现 {len(tools)} 个工具:")
        for i, tool in enumerate(tools[:10], 1):  # 只显示前10个
            print(f"   {i}. {tool['name']}: {tool.get('description', 'N/A')[:60]}...")
        if len(tools) > 10:
            print(f"   ... 还有 {len(tools) - 10} 个工具")

        # 3. 获取资源列表
        print("\n📤 发送资源列表请求...")
        resources_request = {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "resources/list"
        }

        proc.stdin.write(json.dumps(resources_request) + "\n")
        proc.stdin.flush()

        response = proc.stdout.readline()
        if response:
            resources_result = json.loads(response)
            if "result" in resources_result and "resources" in resources_result["result"]:
                resources = resources_result["result"]["resources"]
                print(f"✅ 发现 {len(resources)} 个资源")
                for i, resource in enumerate(resources[:5], 1):
                    print(f"   {i}. {resource['name']}")
            else:
                print("ℹ️  没有发现资源")

        print("\n🎉 本地测试通过!")
        print(f"   - 工具数量: {len(tools)}")
        print(f"   - 服务状态: 正常")
        return True

    except json.JSONDecodeError as e:
        print(f"❌ JSON解析错误: {e}")
        print(f"   原始响应: {response if 'response' in locals() else 'N/A'}")
        return False
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        print("\n🧹 清理资源...")
        proc.stdin.close()
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()

if __name__ == "__main__":
    success = test_mcp_complete()
    sys.exit(0 if success else 1)