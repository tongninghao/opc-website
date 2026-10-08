# 童寧號品牌官网

当前版本：2026-10-08 现代数字化品牌修订，重点为浙江风味礼赠。纯静态 HTML/CSS/JS，无服务端、无支付或订单功能。

## 修改入口
- `scripts/build_site.py`：七个页面的共享导航、页脚、元信息与全部正文。修改后运行生成器；不要只改生成后的 HTML。
- `css/site.css`：共用视觉与响应式布局。
- `js/site.js`：菜单、旧 hash 兼容、微信号复制和礼赠意向携带。
- `assets/media/manifest.json`：响应式图像与原始资料来源/哈希。
- `assets/source/gift-hero-v1.png`：本轮生成的礼盒主视觉原图。
- 原 `assets/images/` 及旧 CSS/JS 保留追溯；新版页面只引用 `assets/media/`、`site.css`、`site.js`。

## 本地生成与检查
```text
python scripts/build_site.py
python scripts/audit_site.py
node --check js/site.js
python scripts/preview.py
```
打开 http://127.0.0.1:18765/index.html?v=20261008-modern-01 。预览禁用缓存，避免读取旧版页面。只改页面不需要 npm 安装。重新处理图片需要 Node.js 与 sharp，运行 `node scripts/optimize-images.cjs`；该脚本读取关联 OPC 资料，不能脱离本目录上级素材独立重建。普通浏览、发布与页面改动均不需要 sharp。

## 页面
首页 `index.html`；礼赠 `pages/gift.html`；热食 `pages/instant.html`；鲜藏 `pages/cold-chain.html`；品牌 `about.html`；空间 `flagship.html`；联系 `contact.html`。
旧 `index.html#about` / `#flagship` 自动转至新页面。无效 hash 保留正常首页，不再空白。

## 发布边界
线上使用腾讯云 Nginx，现有站点根目录 `/var/www/html`。新版仍兼容静态 ZIP 部署。发布前先完成备份、可验证回滚及服务器验收；不要使用旧聊天中的清空线上目录命令。

运行 `python scripts/package_site.py` 可生成仅含网站运行文件的 ZIP，结果保存到 `dist/`，不会上传或发布。生成前会先执行静态检查，ZIP 不包含旧资源包、原始 PNG、资料清单、研究记录或 Git。

本轮详情、截图和验证见 OPC 根目录 `PROJECT_STUDY/WEBSITE_UPGRADE_2026-10-07/`。当前是否已发布必须以 PROJECT_LOG.md 的实际回执为准，不能从代码完成推断上线完成。

## 内容约定
项目是模拟品牌，所有产品、门店与供应链业务均尚未经营。使用创始人的公开称呼“周斌 / Boobi”。邮箱与微信来自已有品牌资料；不把未验证的联系状态写成已验证。不增加年份历史、资质、客户、产能或履约承诺。

## 当前视觉偏好与待验收
现代电商品牌、数字化浙江美食；系统无衬线字体、明确字重、黑白灰与产品主视觉。避免把宋体/国风作为默认方向。页面生成器 BUILD_ID 为 20261008-modern-01；每次重要发布递增，内部页面与 CSS/JS 同步使用版本参数。

10 月 8 日静态及 HTTP 检查通过；新视觉的浏览器复测因工具隔离环境启动故障尚未完成。10 月 7 日的截图与 28 组测量只针对初版。未上线。
