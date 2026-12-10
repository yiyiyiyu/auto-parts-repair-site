# 汽配维修独立站 · Auto Parts Repair Site

汽配 DTC 独立站：用维修教程（动画视频 + 图文指南）吸引车主，顺带销售车主自己能换的简单易损件。
下单走 WhatsApp：客户提交订单后客服核对适配与库存，再发付款方式。

## v2 结构（2026-12-11 重构）

| 页面 | 内容 |
|---|---|
| `index.html` | 首页：换胎视频、按症状找教程、热门教程、配件精选、适配查询 |
| `tutorials/*.html` | 5 个教程页：换轮胎、换雨刮（动画视频+分镜跳转）、换机油机滤、换刹车片、换空调滤芯（图文） |
| `shop.html` | 配件商城：搜索 + 类目/难度筛选 |
| `products/*.html` | 8 个配件详情页：难度、耗时、更换周期、适配说明、配套教程 |
| `faq.html` | 常见问题（下单、适配、退换、质保） |

每页带独立 title/meta/OG 与结构化数据（VideoObject / HowTo / Product / FAQPage），
`sitemap.xml`、`robots.txt` 已生成，教程页可被搜索引擎收录引流。

## 购物车与下单

购物车保存在浏览器 localStorage；提交订单时生成 WhatsApp 消息（配件清单+合计+车型+收货信息）。
联系方式在 `assets/config.js` 的 `SITE_CONFIG.whatsapp` 一处修改。

## 适配查询

`assets/config.js` 的 `FITMENT` 是演示规格数据（轮胎/机油/雨刮），页面已标注「下单前人工复核」。
接入真实适配库时替换该数据即可。

## 教程视频

| 视频 | 时长 |
|---|---|
| `assets/video/tire-change.mp4` 更换轮胎 | 28 s |
| `assets/video/wiper-change.mp4` 更换雨刮片 | 21 s |

Blender 工程在 `source/`。机油、刹车、空调滤芯的动画待补，图文指南已上线占位收录。

## 部署

纯静态站点，无构建步骤（`build_site.py` 在维护者本地生成页面后提交）。
推荐 Cloudflare Pages：连接本仓库，生产分支 `main`，构建命令留空，输出目录 `/`。
绑定自有域名后，把生成时的站点 URL 换成正式域名重新生成 sitemap/canonical。

## 上线前待确认

- [ ] 品牌名 AUTOLAB、8 件配件价格是否为正式售价
- [ ] WhatsApp 号码是否为本业务客服号（`assets/config.js`）
- [ ] 商品图为 AI 棚拍演示图，正式售卖请换实拍
- [ ] 换轮胎视频中的车辆模型（three.js 示例 Ferrari）未确认商用授权，对外推广前替换
- [ ] 发货时效、退换政策按实际经营情况核对 `faq.html`
- [ ] 绑定域名后提交 sitemap 到 Google Search Console / 百度站长
