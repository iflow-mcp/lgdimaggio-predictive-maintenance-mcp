#!/usr/bin/env python3
"""简单的MCP测试脚本"""
import subprocess
import json
import sys

def test_mcp():
    # 启动MCP服务
    cmd = ["uvx", "--from", ".", "predictive-maintenance-mcp"]
    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd="/Users/jiashuowang/MCPs/auto-mcp-upload/data/1145",
        text=True
    )

    # 发送初始化请求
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

    try:
        # 发送请求
        proc.stdin.write(json.dumps(init_request) + "\n")
        proc.stdin.flush()

        # 读取响应
        response = proc.stdout.readline()
        print(f"初始化响应: {response}")

        # 发送tools/list请求
        tools_request = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list"
        }

        proc.stdin.write(json.dumps(tools_request) + "\n")
        proc.stdin.flush()

        # 读取响应
        response = proc.stdout.readline()
        print(f"工具列表响应: {response}")

        # 解析工具数量
        if response:
            result = json.loads(response)
            if "result" in result and "tools" in result["result"]:
                tools = result["result"]["tools"]
                print(f"✅ 成功! 发现 {len(tools)} 个工具")
                for tool in tools:
                    print(f"  - {tool['name']}")
                return True
            else:
                print(f"❌ 响应格式错误: {response}")
                return False
        else:
            print("❌ 没有收到响应")
            return False

    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False
    finally:
        proc.terminate()
        proc.wait()

if __name__ == "__main__":
    success = test_mcp()
    sys.exit(0 if success else 1)