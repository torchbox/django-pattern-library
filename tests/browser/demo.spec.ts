import AxeBuilder from '@axe-core/playwright';
import { expect, test } from './fixtures.js';

import { nextControl } from './keyboard.js';

const wcagTags = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'];
const djangoPage = 'patterns/pages/test_page/test_page.html';
const jinjaPage = 'patterns_jinja/pages/test_page/test_page.html';

test('library shell passes accessibility checks', async ({ page }) => {
    await page.goto('./');
    await expect(page.getByRole('heading', { level: 1 })).toHaveText(
        'Django Pattern Library',
    );
    const results = await new AxeBuilder({ page })
        .exclude('iframe')
        .withTags(wcagTags)
        .analyze();
    expect(results.violations).toEqual([]);
});

test('keyboard search opens a pattern and its configuration', async ({
    page,
    browserName,
}) => {
    await page.goto('./');
    const name = 'Pretty name for test molecule';
    const search = page.getByRole('textbox', {
        name: 'Search pattern library',
    });
    await search.fill(name);
    await search.press('Enter');
    await page.keyboard.press(nextControl(browserName));
    await expect(page.locator(':focus')).toHaveText(name);
    await page.keyboard.press('Enter');
    await expect(page.getByRole('heading', { level: 2 })).toHaveText(name);

    const config = page.getByRole('tab', { name: 'Template config' });
    await config.focus();
    await config.press('Enter');
    await expect(page.locator('code.yaml')).toBeVisible();
    await expect(page.locator('code.yaml')).toContainText(name);
});

test('search preserves the text and destination of a pattern link', async ({
    page,
}) => {
    await page.goto('./');
    const name = 'Example <button> & label';
    const source = page.locator('a.list__item-link').first();
    const href = await source.getAttribute('href');
    await source.evaluate((link, label) => {
        const emphasis = document.createElement('em');
        emphasis.id = 'custom-pattern-label';
        emphasis.textContent = label;
        link.replaceChildren(emphasis);
    }, name);

    const search = page.getByRole('textbox', {
        name: 'Search pattern library',
    });
    await search.fill('<button>');
    await search.press('Enter');
    const result = page.getByRole('link', { name, exact: true });
    await expect(result).toBeVisible();
    expect(
        await result.evaluate(
            (link) => link instanceof HTMLAnchorElement && link.pathname,
        ),
    ).toBe(href);
    await expect(page.locator('#custom-pattern-label')).toHaveCount(1);
});

for (const [template, title] of [
    [djangoPage, 'Test page'],
    [jinjaPage, 'Jinja test page'],
] as const) {
    test(`rendered full page passes accessibility checks: ${title}`, async ({
        page,
    }) => {
        await page.goto(`render-pattern/${template}`);
        await expect(page.getByRole('heading', { level: 1 })).toHaveText(title);
        const results = await new AxeBuilder({ page })
            .withTags(wcagTags)
            .analyze();
        expect(results.violations).toEqual([]);
    });
}

test('iframe reports its viewport after keyboard and free resizing', async ({
    page,
}) => {
    await page.goto(`pattern/${djangoPage}`);
    const preview = page.locator('iframe');
    await expect(
        preview.contentFrame().getByRole('heading', { level: 1 }),
    ).toHaveText('Test page');
    await expect(preview).toHaveCSS('resize', 'both');

    const medium = page.getByRole('button', { name: 'M', exact: true });
    await medium.focus();
    await page.keyboard.press('Enter');
    await expect(medium).toHaveAttribute('aria-pressed', 'true');
    const readout = page.locator('.js-iframe-size');
    await expect(readout).toHaveText(/^768 x \d+$/u);

    const box = await preview.boundingBox();
    if (!box) {
        throw new Error('Cannot drag a hidden preview');
    }
    const x = box.x + box.width - 3;
    const y = box.y + box.height - 3;
    await page.mouse.move(x, y);
    await page.mouse.down();
    await page.mouse.move(x - 48, y + 26, { steps: 4 });
    await page.mouse.up();

    await expect(medium).toHaveAttribute('aria-pressed', 'false');
    const size = await preview
        .contentFrame()
        .locator('html')
        .evaluate(() => ({
            width: globalThis.innerWidth,
            height: globalThis.innerHeight,
        }));
    expect(size.width).toBeLessThan(768);
    expect(size.height).toBeGreaterThan(box.height);
    await expect(readout).toHaveText(`${size.width} x ${size.height}`);
    await page.getByRole('button', { name: 'Full' }).click();
    await expect(preview).toHaveCSS(
        'width',
        `${await preview.evaluate((frame) => frame.parentElement?.clientWidth)}px`,
    );
});
