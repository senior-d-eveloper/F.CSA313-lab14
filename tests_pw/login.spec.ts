import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

// demo файлыг file:// URL болгоно (зам дахь зай, кирилл үсгийг зөв кодлоно)
const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

// Аль хуудсыг шалгахаа орчны хувьсагчаар сольно:
//   DEMO=demo-v2.html npx playwright test
const DEMO = process.env.DEMO ?? 'demo-v1.html';

test(`id локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('#loginBtn').click();
});

// Ажил 3: AI-ийн санал болгосон (self-healing) локатор.
// demo-v2.html-ийн DOM-ыг AI-д өгч "#loginBtn-ийн оронд шинэ локатор" гэж хүссэн
// (prompts/ajil3.md). AI-ийн 1-р санал: form.auth-form button[type="submit"].
// Энэ засвар нь v2-ийн DOM-д зориулагдсан тул v2 дээр л ажиллуулна.
test('self-healing локатор (AI санал) — demo-v2.html', async ({ page }) => {
  await page.goto(pageUrl('demo-v2.html'));
  const btn = page.locator('form.auth-form button[type="submit"]');
  await expect(btn).toHaveCount(1);            // локатор цор ганц элемент олж байгааг батална
  await expect(btn).toHaveText('Нэвтрэх');     // зөв товч мөн эсэх
  await btn.click();
});

// Ажил 3: семантик локатор — хэрэглэгчийн харж буй үүрэг + нэрээр (DEMO-оор v1/v2 сольно)
test(`семантик локатор getByRole — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.getByRole('button', { name: 'Нэвтрэх' }).click();
});
