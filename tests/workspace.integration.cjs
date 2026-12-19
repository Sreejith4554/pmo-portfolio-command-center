/* Run against a workspace built from the synthetic CSV template with a literal markup label. */
const assert = require('node:assert/strict');
const { chromium } = require('playwright');

(async () => {
  const base = process.env.PMO_TEST_URL || 'http://127.0.0.1:8766';
  const browser = await chromium.launch({
    executablePath: process.env.PMO_BROWSER_EXECUTABLE || undefined,
    args: ['--disable-dev-shm-usage', '--no-zygote', '--single-process'],
  });
  try {
    const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.goto(base);
    await page.locator('.kpi').first().waitFor();
    assert.equal(await page.locator('#mode').innerText(), 'IMPORTED');
    assert.match(await page.locator('#period').innerText(), /<b>Imported example<\/b>/);
    assert.equal(await page.locator('#period b').count(), 0);
    for (let view = 0; view < 7; view++) {
      await page.locator(`[data-page="${view}"]`).click();
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
    }
    await page.locator('#project-select').selectOption('P03');
    const before = await (await fetch(base + '/api/portfolio')).json();
    const forecast = before.projects.find(project => project.project_id === 'P03').forecast_cost;
    await page.locator('#edit-value').fill(String(forecast + 100));
    await page.getByText('Save scenario', { exact: true }).click();
    await page.getByText('Scenario saved.', { exact: false }).waitFor();
    await page.reload();
    await page.locator('.kpi').first().waitFor();
    assert.equal(await page.locator('#mode').innerText(), 'SAVED SCENARIO');
    const after = await (await fetch(base + '/api/portfolio')).json();
    assert.equal(after.projects.find(project => project.project_id === 'P03').forecast_cost, forecast + 100);
    const report = await (await fetch(base + '/api/report')).text();
    assert.match(report, /Imported portfolio data/);
    await page.locator('#export').click();
    await page.getByText('Exported 14 tables', { exact: false }).waitFor();
    assert.deepEqual(errors, []);
    console.log('Imported Chromium workspace: literal text, seven mobile views, saved financial edit, report, and export passed.');
  } finally {
    await browser.close();
  }
})().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
