import { expect, test } from './fixtures.js';

const example = 'pattern/patterns/pages/test_page/test_page.html';

test.describe('touch navigation', () => {
    test.use({
        hasTouch: true,
        isMobile: async ({ browserName }, use) => {
            await use(browserName !== 'firefox');
        },
        viewport: async ({ browserName }, use) => {
            // iPhone 13 and Pixel 7 viewport sizes in CSS pixels.
            await use(
                browserName === 'webkit'
                    ? { width: 390, height: 844 }
                    : { width: 412, height: 915 },
            );
        },
    });

    test('expand and collapse the menu by touch', async ({ page }) => {
        await page.goto(example);
        const menu = page.getByRole('button', { name: 'Pattern navigation' });
        const navigation = page.getByRole('navigation');
        await expect(navigation).toHaveCount(0);
        await menu.tap();
        await expect(navigation).toBeVisible();
        await menu.tap();
        await expect(navigation).toHaveCount(0);
    });
});

test('the mobile navigation icon reflects its state', async ({
    browserName,
    page,
}) => {
    // biome-ignore lint/suspicious/noSkippedTests: The reference pixels target Chromium.
    test.skip(
        browserName !== 'chromium',
        'The image references use Chromium rasterization',
    );
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto(example);
    const menu = page.getByRole('button', { name: 'Pattern navigation' });
    await expect(menu).toHaveScreenshot('collapsed-menu.png');
    await menu.click();
    await expect(menu).toHaveScreenshot('expanded-menu.png');
});

test.describe('without JavaScript', () => {
    test.use({ javaScriptEnabled: false });

    test('preview and standalone page remain readable', async ({ page }) => {
        await page.goto(example);
        await expect(
            page.frameLocator('iframe').getByRole('heading', { level: 1 }),
        ).toHaveText('Test page');
        await page.getByRole('heading', { level: 2 }).getByRole('link').click();
        await expect(page.getByRole('heading', { level: 1 })).toHaveText(
            'Test page',
        );
    });
});

test('search finds the last entry in a large catalogue and clears the results', async ({
    page,
}) => {
    await page.addInitScript(() => {
        document.addEventListener(
            'DOMContentLoaded',
            () => {
                const nav = document.querySelector('#sidebar-nav');
                if (!nav) {
                    return;
                }
                for (let index = 0; index < 1000; index++) {
                    const link = document.createElement('a');
                    link.className = 'list__item-link';
                    link.href = `#example-${index}`;
                    link.textContent = `Sample pattern ${index}`;
                    nav.append(link);
                }
            },
            { capture: true },
        );
    });
    await page.goto(example);
    const search = page.getByRole('textbox', {
        name: 'Search pattern library',
    });
    await search.fill('Sample pattern 999');
    await search.press('Enter');
    const results = page
        .locator('#js-pattern-search-results-container')
        .getByRole('link');
    await expect(results).toHaveCount(1);
    await expect(results).toHaveAttribute('href', /#example-999$/u);
    await search.clear();
    await expect(results).toHaveCount(0);
});
