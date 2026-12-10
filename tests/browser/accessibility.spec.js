import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

// macOS WebKit uses Option+Tab to include links in keyboard navigation.
function nextControl(browserName) {
    return browserName === 'webkit' && process.platform === 'darwin'
        ? 'Alt+Tab'
        : 'Tab';
}

test('keyboard users can bypass navigation and select pattern panels', async ({
    page,
    browserName,
}) => {
    await page.goto('./');
    await page.keyboard.press(nextControl(browserName));
    const skip = page.getByRole('link', { name: 'Skip to pattern details' });
    await expect(skip).toBeFocused();
    await skip.press('Enter');
    await expect(page.getByRole('main')).toBeFocused();

    const list = page.getByRole('tablist', { name: 'Pattern information' });
    const docs = list.getByRole('tab', { name: 'Template docs' });
    const config = list.getByRole('tab', { name: 'Template config' });
    const source = list.getByRole('tab', { name: 'Template source' });
    await docs.focus();
    await docs.press('ArrowLeft');
    await expect(source).toBeFocused();
    await expect(source).toHaveAttribute('aria-selected', 'true');
    await source.press('Home');
    await expect(docs).toBeFocused();
    await docs.press('ArrowRight');
    await expect(config).toBeFocused();
    await page.keyboard.press(nextControl(browserName));
    await expect(
        page.getByRole('tabpanel', { name: 'Template config' }),
    ).toBeFocused();
});

test('collapsed mobile navigation keeps focus in visible controls', async ({
    page,
    browserName,
}) => {
    await page.setViewportSize({ width: 320, height: 800 });
    await page.goto('./');
    const menu = page.getByRole('button', { name: 'Pattern navigation' });
    const search = page.getByRole('textbox', {
        name: 'Search pattern library',
    });
    await expect(menu).toHaveAttribute('aria-expanded', 'false');
    await menu.focus();
    await page.keyboard.press(nextControl(browserName));
    await expect(
        page.getByRole('heading', { level: 2 }).getByRole('link'),
    ).toBeFocused();

    await menu.press('Space');
    await expect(menu).toHaveAttribute('aria-expanded', 'true');
    await page.keyboard.press(nextControl(browserName));
    await expect(search).toBeFocused();
    await search.fill('missing pattern name');
    await search.press('Enter');
    await expect(page.getByRole('status')).toHaveText('No results found.');
    await search.fill('test');
    await search.press('Enter');
    await expect(page.getByRole('status')).toHaveText(/\d+ results? found\./);
    await search.fill('');
    await expect(page.getByRole('status')).toBeEmpty();
    await expect(page.getByRole('navigation')).toBeVisible();
    await menu.press('Space');
    await expect(menu).toBeFocused();
    await expect(search).toHaveCount(0);
    for (const selector of ['html', 'main']) {
        const dimensions = await page.locator(selector).evaluate((element) => ({
            available: element.clientWidth,
            required: element.scrollWidth,
        }));
        expect(dimensions.required).toBeLessThanOrEqual(dimensions.available);
    }

    const checks = await new AxeBuilder({ page }).exclude('iframe').analyze();
    expect(checks.violations).toEqual([]);
});
