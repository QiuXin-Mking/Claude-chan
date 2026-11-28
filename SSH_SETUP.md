# GitHub SSH 认证配置（本机长期方案）

本项目仓库 `git@github.com:QiuXin-Mking/Claude-chan.git` 使用 SSH 认证，一次配置长期有效，不需要刷新 token。

## 一、本机已完成的配置

1. **清除了两条 URL 重写规则**（它们会把 SSH 强制转成 HTTPS，导致 SSH key 永远不生效）：
   ```bash
   git config --global --unset-all url.https://github.com/.insteadof
   git config --global --unset-all url.https://.insteadof
   ```
2. **远程地址改为 SSH**：`git remote set-url origin git@github.com:QiuXin-Mking/Claude-chan.git`
3. **SSH 配置** `~/.ssh/config` 追加了 `Host github.com` 条目，指定使用 `~/.ssh/id_rsa`。

## 二、你需要做的一步：把公钥加到 GitHub

本机用于 GitHub 的公钥（`~/.ssh/id_rsa.pub`）：

```
ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAACAQDe8ovTSMRkYaU+oK+PmMq+FAADtC8bfjQij9/0cTr0fhyrRrzgK1ba7wiIKrisuAfJ/H8ftVnWXusD4b046n6q2exgG1ueeA3SGEt86LoHhjRDXX90yqNixWzryjD69cVE0rvjYTenCYV9SD+oUarYTJ4QOYuueSpYxkiHUhL5fizos0G6b+JA2TSHOiWVUWcuQNcOAc5sMLr/5OP+OSQnyjwRlu4eDdDZlx4j106p2noSutXtWU/qUklVveGPnNWTMqfBvpAPmx12LE1gYvSwiuBMpzEnIFn71V/zMzNCQRaHDpH5rwqGU6XkD5yjjYSS2VslsyJ0vxYd/+SvrWnj8ZIDRibd2NH0nVpaEaIWEGPJS206FEvmM64sqBkQWvu/8d8+R5U67o+ce/XxIik9739QXNRYDFFTxBV62zHqRoF78oR7dw/gKDjW2UJpltA+KP+f5MoO1Iudfs85HmyC1+Mzi0jg0BHNNsEKC/wAB+p6LGoZYZH43PEWqm7qry/n4S1nHgX8sKvuivl18IC/iMR7e9Oc3R6wB5AibqOCPo29bET4avoFhAth/pQdzMWX8Yfx3FrHsC3waQfyMGSkrvOVeCO/c268gbBa/H4tTEbORxtuctE+zIBDCzYDk3+81/Ew1vI3uRzr9JprslEAADItIpTz/mnTYrLkh9JsLQ== 1322053516@example.com
```

指纹（用于核对）：`SHA256:YHt/JXU62S42Vba6j7Cz6o2kTcTPTGp1XwoVpryX808`

步骤：
1. 打开 <https://github.com/settings/keys>（Settings → SSH and GPG keys）
2. 点 **New SSH key**
3. Title 填 `WorkBuddy-PC` 或任意名称，Key type 选 `Authentication Key`
4. 粘贴上面的公钥全文，点 **Add SSH key**

> 这把是 4096 位 RSA key，2024 年生成，本机其它服务器也在用。若担心共用风险，可另外生成 ed25519 专用于 GitHub（不覆盖现有 key）：
> `ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519_github -C "github-claude-chan"`
> 然后把 `~/.ssh/config` 里 `IdentityFile` 改成新 key 路径即可。

## 三、添加后验证并推送

```bash
ssh -T git@github.com          # 应显示 Hi QiuXin-Mking! You've successfully authenticated...
cd C:/Users/Administrator/WorkBuddy/2026-11-26-16-53-50/eva-lineart
git push -u origin main --follow-tags
```

## 四、故障排查

- 若 `ssh -T` 仍 Permission denied：确认公钥已保存、指纹一致；Windows 上可试 `ssh -vT git@github.com` 看是否读到 `id_rsa`。
- 若报 `Invalid username or token`：说明仍走了 HTTPS（`git remote -v` 检查地址是否已是 `git@github.com:` 开头）。
- 私钥 `~/.ssh/id_rsa` 绝不要提交到任何仓库或发给他人。
