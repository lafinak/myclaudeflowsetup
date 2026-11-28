// Usage: node build_pdf.js <input.html> <output.pdf> "<footer text>"
const { chromium } = require('playwright');
(async () => {
  const [,, htmlPath, pdfPath, footerText] = process.argv;
  const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || '/opt/pw-browsers/chromium', args: ['--no-sandbox'] });
  const page = await browser.newPage();
  await page.goto('file://' + htmlPath, { waitUntil: 'load' });
  await page.pdf({ path: pdfPath, format: 'A4', printBackground: true, displayHeaderFooter: true,
    margin: { top: '22mm', bottom: '22mm', left: '22mm', right: '20mm' }, headerTemplate: '<div></div>',
    footerTemplate: `<div style="font-size:8pt;width:100%;padding:0 20mm;display:flex;justify-content:space-between;color:#666;font-family:DejaVu Sans"><span>${footerText}</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>` });
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
