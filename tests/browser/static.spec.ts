import { createHash } from 'node:crypto';
import { expect, test } from './fixtures.js';

test('the published mirror links to working previews', async ({ page }) => {
    await page.goto('./');
    const links = await page
        .locator('a.list__item-link')
        .evaluateAll((elements) =>
            elements.map((element) => element.getAttribute('href')),
        );
    expect(links.length).toBeGreaterThan(0);
    for (const href of links) {
        if (!href) {
            throw new Error('Missing pattern link');
        }
        await page.goto(href);
        await expect(
            page.locator('iframe').contentFrame().locator('body'),
        ).toBeVisible();
        await expect(
            page.getByRole('tab', { name: 'Template source' }),
        ).toBeVisible();
    }
});

test('a static host can authorise the mirrored scripts by hash', async ({
    page,
    request,
}) => {
    // Model the SRI attributes and CSP header supplied by a static hosting pipeline.
    const hashes = new Map<string, string>();
    for (const path of [
        'pattern_library/dist/bundle.js',
        'main.js',
        'sprite-preview.js',
    ]) {
        const response = await request.get(`static/${path}`);
        await expect(response).toBeOK();
        const hash = createHash('sha256')
            .update(await response.body())
            .digest('base64');
        hashes.set(new URL(response.url()).pathname, `sha256-${hash}`);
    }
    const sources = Array.from(hashes.values(), (value) => `'${value}'`).join(
        ' ',
    );
    await page.route('**/*.html', async (route) => {
        const response = await route.fetch();
        let body = await response.text();
        for (const [src, integrity] of hashes) {
            body = body.replaceAll(
                `src="${src}"`,
                `src="${src}" integrity="${integrity}"`,
            );
        }
        await route.fulfill({
            response,
            body,
            headers: {
                ...response.headers(),
                'content-security-policy': `default-src 'self'; script-src ${sources} 'strict-dynamic'; object-src 'none'; base-uri 'none'`,
            },
        });
    });
    await page.goto('pattern/patterns/pages/test_page/test_page.html');
    await page.getByRole('tab', { name: 'Template source' }).click();
    await expect(page.locator('code.django')).toBeVisible();
    const preview = page.frameLocator('iframe');
    await expect(
        preview.getByRole('list', { name: 'Available icons' }).first(),
    ).toBeVisible();
    await expect(
        preview.locator('[data-accordion-toggle]').last(),
    ).toHaveAttribute('aria-expanded', 'false');
});
