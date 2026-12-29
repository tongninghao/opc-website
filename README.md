# 童寧號品牌官网

当前版本：v5.1.0（构建20261225-film-v2）。重点为浙江风味礼赠；新增品牌故事子导航、供应链构想、首页品牌宣传片。纯静态 HTML/CSS/JS，无服务端、无支付或订单功能。

## 修改入口
- `scripts/build_site.py`：八个页面的共享导航、页脚、元信息与全部正文。修改后运行生成器；不要只改生成后的 HTML。
- `css/site.css`：共用视觉与响应式布局。
- `js/site.js`：菜单、旧 hash 兼容、微信号复制和礼赠意向携带。
- `js/film.js`：宣传片的静音播放、暂停、视口/后台状态、减少动态效果偏好及播放失败回退。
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
打开 http://127.0.0.1:18765/index.html?v=20261225-film-v2 。预览禁用缓存并支持 MP4 字节范围请求。只改页面不需要 npm 安装。重新处理图片需要 Node.js 与 sharp，运行 `node scripts/optimize-images.cjs`；该脚本读取关联 OPC 资料，不能脱离本目录上级素材独立重建。普通浏览、发布与页面改动均不需要 sharp。

## 页面
首页 `index.html`；礼赠 `pages/gift.html`；热食 `pages/instant.html`；鲜藏 `pages/cold-chain.html`；品牌 `about.html`；供应链 `supply-chain.html`；空间 `flagship.html`；联系 `contact.html`。
旧 `index.html#about` / `#flagship` 自动转至新页面。无效 hash 保留正常首页，不再空白。

## 发布边界
线上使用腾讯云 Nginx，现有站点根目录 `/var/www/html`。新版仍兼容静态 ZIP 部署。发布前先完成备份、可验证回滚及服务器验收；不要使用旧聊天中的清空线上目录命令。

运行 `python scripts/package_site.py` 可生成仅含网站运行文件的 ZIP，结果保存到 `dist/`，不会上传或发布。生成前会先执行静态检查，ZIP 不包含旧资源包、原始 PNG、资料清单、研究记录或 Git。

正式版本号位于 `version.json`，发布说明见 `CHANGELOG.md`。运行 `python scripts/package_site.py --release` 生成 `dist/tongninghao-v5.1.0.zip` 和逐文件 SHA-256 清单。GitHub 标签 `v5.1.0` 与服务器实际版本分别核验。

本轮详情、截图和验证见 OPC 根目录 `PROJECT_STUDY/WEBSITE_UPGRADE_2026-10-07/`。当前是否已发布必须以 PROJECT_LOG.md 的实际回执为准，不能从代码完成推断上线完成。

## 内容约定
项目是模拟品牌，所有产品、门店与供应链业务均尚未经营。使用创始人的公开称呼“周斌 / Boobi”。邮箱与微信来自已有品牌资料；不把未验证的联系状态写成已验证。不增加年份历史、资质、客户、产能或履约承诺。

## 当前视觉偏好与待验收
现代电商品牌、数字化浙江美食；系统无衬线字体、明确字重、黑白灰与产品主视觉。避免把宋体/国风作为默认方向。页面生成器 BUILD_ID 为 20261225-film-v2；每次重要发布递增，内部页面与 CSS/JS 同步使用版本参数。

10 月 9 日八页静态、15个导航页面/参数组合、24项导航/视频状态测试、78张WebP、MP4全帧解码与范围加载检查通过。状态测试使用 Node 事件/DOM测试环境，不是实际浏览器。新视觉及真实设备播放复测因工具隔离环境启动故障尚未完成。10 月 7 日截图与28组测量只针对初版。未上线。

## 《这一口，有人惦记》V2

首页首屏后、产品前的 #brand-film 加载原版 126 秒 MP4（1280×720，H.264，AAC 立体声）。进入视口后静音播放，可手动开声、拖动进度或全屏。减弱动态效果或节省数据时点击播放。旧版文件保留，供旧链接使用。

后续更换时，使用新的版本文件名，同步封面、视频清单、生成脚本、版本信息、打包白名单、媒体测试及小程序地址。保留原生控件和 HTTPS 字节范围支持。

验证命令：预览启动后运行 `python scripts/audit_preview.py`、`python scripts/audit_media.py`、`node scripts/test_interactions.cjs`。这些检查不等于真实浏览器/设备验收。
