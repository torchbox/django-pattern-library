import AxeBuilder from '@axe-core/playwright';
import { expect, test } from './fixtures.js';

for (const [scheme, background, brand] of [
    ['light', 'rgb(255, 255, 255)', 'rgb(53, 68, 110)'],
    ['dark', 'rgb(23, 27, 29)', 'rgb(194, 212, 255)'],
] as const) {
    test(`default and branded shell in ${scheme} mode`, async ({ page }) => {
        await page.emulateMedia({ colorScheme: scheme });
        await page.goto('pattern/patterns/pages/test_page/test_page.html');
        await expect(page.getByRole('main')).toHaveCSS(
            'background-color',
            background,
        );
        // Default browser placeholder styles can lack contrast in dark mode.
        const search = page.getByRole('textbox', {
            name: 'Search pattern library',
        });
        await expect(search).toHaveCSS('background-color', background);
        const placeholder = await search.evaluate(
            (input) => getComputedStyle(input, '::placeholder').color,
        );
        await expect(page.locator('.heading--iframe-size')).toHaveCSS(
            'color',
            placeholder,
        );
        // Include the active sidebar group and syntax-highlighted YAML in the scan.
        await page.getByText('Template config', { exact: true }).click();
        const shell = new AxeBuilder({ page }).exclude('iframe');
        expect((await shell.analyze()).violations).toEqual([]);

        // A project stylesheet loads after the bundle via CUSTOM_CSS.
        await page.addStyleTag({
            content: `
            :root { --color-primary: #35446e; --color-on-primary: #fff; }
            @media (prefers-color-scheme: dark) {
                :root { --color-primary: #c2d4ff; --color-on-primary: #192340; }
            }`,
        });
        await expect(page.getByRole('banner')).toHaveCSS(
            'background-color',
            brand,
        );
        expect((await shell.analyze()).violations).toEqual([]);
        expect(
            await page
                .frameLocator('iframe')
                .locator('html')
                .evaluate((root) =>
                    getComputedStyle(root).getPropertyValue('--color-primary'),
                ),
        ).toBe('');
    });
}
