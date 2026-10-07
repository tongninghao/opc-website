/* Run with Node and sharp installed. Originals remain untouched. */
const fs = require('node:fs/promises');
const path = require('node:path');
const crypto = require('node:crypto');
const sharp = require('sharp');
const root = path.resolve(__dirname, '..');
const opc = path.resolve(root, '..');
const entries = {
  'gift-hero': 'assets/source/gift-hero-v1.png',
  'gift-homecoming': 'assets/images/products/gift/礼盒首图.webp',
  'gift-loquat': 'assets/images/products/gift/枇杷礼盒.webp',
  'gift-bayberry': 'assets/images/products/gift/杨梅礼盒.webp',
  'gift-zongzi': 'assets/images/products/gift/粽子礼盒.webp',
  'gift-mooncake': 'assets/images/products/gift/月饼礼盒.webp',
  'gift-dendrobium': 'assets/images/products/gift/石斛礼盒.webp',
  'gift-pork': 'assets/images/products/gift/猪油渣礼盒.webp',
  'noodles': 'assets/images/products/instant/堂食三鲜面.webp',
  'rice-cake': 'assets/images/products/instant/堂食年糕.webp',
  'fried-noodles': 'assets/images/products/instant/堂食炒面.webp',
  'takeaway': 'assets/images/products/instant/包装合集.webp',
  'wonton': 'assets/images/products/cold-chain/手工燕皮馄饨.webp',
  'fish-balls': 'assets/images/products/cold-chain/鱼丸产品图.webp',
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
    const widths = [...new Set([480, 960, Math.min(1600, meta.width)].filter(w => w <= meta.width))].sort((a,b) => a-b);
    const variants = [];
    for (const width of widths) {
      const file = `assets/media/${name}-${width}.webp`;
      const info = await sharp(bytes).rotate().resize({ width, withoutEnlargement: true }).webp({ quality: 79, effort: 6 }).toFile(path.join(root, file));
      variants.push({ file, width: info.width, height: info.height, bytes: info.size });
    }
    manifest[name] = { source: path.relative(opc, input).replaceAll('\\', '/'), sha256: crypto.createHash('sha256').update(bytes).digest('hex'), originalBytes: bytes.length, width: meta.width, height: meta.height, variants };
  }
  const qr = path.join(opc, '视觉资产/品宣类/WeChat.png');
  await sharp(qr).resize({width: 512, withoutEnlargement: true, kernel: 'nearest'}).png().toFile(path.join(out, 'wechat-qr.png'));
  await sharp(path.join(root, 'assets/images/logo.webp')).resize(96, 96).png().toFile(path.join(out, 'favicon.png'));
  await sharp(path.join(root, 'assets/images/logo.webp')).resize(128, 128).webp({quality: 90}).toFile(path.join(out, 'brand-mark.webp'));
  await fs.writeFile(path.join(root, 'assets/media/manifest.json'), JSON.stringify(manifest, null, 2) + '\n');
  console.log(`Prepared ${Object.keys(manifest).length} responsive image families; originals preserved.`);
}
main().catch(error => { console.error(error); process.exitCode = 1; });
