/* Run with Node and sharp installed. Originals remain untouched. */
const fs = require('node:fs/promises');
const path = require('node:path');
const crypto = require('node:crypto');
const sharp = require('sharp');
const root = path.resolve(__dirname, '..');
const opc = path.resolve(root, '..');
const entries = {
  'gift-hero': 'assets/source/gift-hero-v1.png',
  'gift-homecoming': '../视觉资产/网页图片备份/products/gift/礼盒首图.png',
  'gift-loquat': 'assets/images/products/gift/枇杷礼盒.webp',
  'gift-bayberry': 'assets/images/products/gift/杨梅礼盒.webp',
  'gift-zongzi': 'assets/images/products/gift/粽子礼盒.webp',
  'gift-mooncake': 'assets/images/products/gift/月饼礼盒.webp',
  'gift-dendrobium': 'assets/images/products/gift/石斛礼盒.webp',
  'gift-pork': 'assets/images/products/gift/猪油渣礼盒.webp',
  'noodles': 'assets/images/products/instant/堂食三鲜面.webp',
  'rice-cake': 'assets/images/products/instant/堂食年糕.webp',
  'fried-noodles': 'assets/images/products/instant/堂食炒面.webp',
  'takeaway': '../视觉资产/网页图片备份/products/instant/包装合集.png',
  'wonton': 'assets/images/products/cold-chain/手工燕皮馄饨.webp',
  'fish-balls': 'assets/images/products/cold-chain/鱼丸产品图.webp',
  'supply-prep': '../视觉资产/网页图片备份/products/cold-chain/鱼肉初加工.png',
  'supply-production': '../视觉资产/网页图片备份/products/cold-chain/鱼丸产线.png',
  'supply-warehouse': '../视觉资产/网页图片备份/products/cold-chain/冷库装货.png',
  'supply-packing': '../视觉资产/网页图片备份/products/cold-chain/发货打包.png',
  'supply-store': '../视觉资产/网页图片备份/products/cold-chain/店铺配送.png',
  'supply-home': '../视觉资产/网页图片备份/products/cold-chain/送货上门.png',
  'space': 'assets/images/flagship/space.webp',
  'store': 'assets/images/flagship/flagship-store.webp',
  'dining': 'assets/images/flagship/dining.webp',
  'detail': 'assets/images/flagship/detail.webp',
  'brand': 'assets/images/logo.webp',
  'founder': '../视觉资产/品宣类/肖像.png',
};
async function main() {
  const out = path.join(root, 'assets/media');
  await fs.mkdir(out, { recursive: true });
  const manifest = {};
  for (const [name, source] of Object.entries(entries)) {
    const input = path.resolve(root, source);
    const bytes = await fs.readFile(input);
    const meta = await sharp(bytes).metadata();
    const highDetail = ['gift-homecoming', 'takeaway'].includes(name);
    const supply = name.startsWith('supply-');
    const quality = highDetail ? 92 : supply ? 88 : 79;
    const candidates = highDetail || supply ? [640, 1280, meta.width] : [480, 960, Math.min(1600, meta.width)];
    const widths = [...new Set(candidates.filter(w => w <= meta.width))].sort((a,b) => a-b);
    const variants = [];
    for (const width of widths) {
      const file = `assets/media/${name}${highDetail ? '-hq-v2' : ''}-${width}.webp`;
      const info = await sharp(bytes).rotate().resize({ width, withoutEnlargement: true }).webp({ quality, effort: 6 }).toFile(path.join(root, file));
      variants.push({ file, width: info.width, height: info.height, bytes: info.size });
    }
    manifest[name] = { source: path.relative(opc, input).replaceAll('\\', '/'), sha256: crypto.createHash('sha256').update(bytes).digest('hex'), originalBytes: bytes.length, width: meta.width, height: meta.height, quality, variants };
  }
  const qr = path.join(opc, '视觉资产/品宣类/WeChat.png');
  await sharp(qr).resize({width: 512, withoutEnlargement: true, kernel: 'nearest'}).png().toFile(path.join(out, 'wechat-qr.png'));
  await sharp(path.join(root, 'assets/images/logo.webp')).resize(96, 96).png().toFile(path.join(out, 'favicon.png'));
  await sharp(path.join(root, 'assets/images/logo.webp')).resize(128, 128).webp({quality: 90}).toFile(path.join(out, 'brand-mark.webp'));
  await fs.writeFile(path.join(root, 'assets/media/manifest.json'), JSON.stringify(manifest, null, 2) + '\n');
  console.log(`Prepared ${Object.keys(manifest).length} responsive image families; originals preserved.`);
}
main().catch(error => { console.error(error); process.exitCode = 1; });
