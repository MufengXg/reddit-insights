# 测试和诊断工具

此目录包含用于测试和诊断的脚本，不属于核心 Skill 功能。

## 文件说明

| 文件 | 用途 |
|------|------|
| `test_skill.py` | 完整测试套件，测试所有模块 |
| `test_setup.py` | 快速测试配置和 API 连接 |
| `test_offline.py` | 离线测试（使用模拟数据，无需 Reddit 连接） |
| `diagnose_reddit.py` | Reddit 连接详细诊断 |
| `debug_401.py` | 401 认证错误诊断 |
| `verify_credentials.py` | 验证凭据格式 |
| `debug_network.py` | 网络连接调试 |

## 使用方法

```bash
cd tests

# 测试配置
python test_setup.py

# 离线测试
python test_offline.py

# 诊断连接问题
python diagnose_reddit.py
```
