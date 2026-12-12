import type { Page } from '@playwright/test';
import { test as controlTest } from '@playwright/test';

import { expect, test } from './fixtures.js';

declare global {
    function recordCspViolation(
        url: string,
        directive: string,
        blocked: string,
    ): Promise<void>;
}

async function collectViolations(page: Page) {
    const violations: string[] = [];
    // Firefox can report parser-time violations before the frame listener runs.
    page.on('console', (message) => {
        if (
            message.type() === 'error' &&
            message.text().includes('Content-Security-Policy')
        ) {
            violations.push(`${message.location().url} ${message.text()}`);
        }
    });
    await page.exposeFunction(
        'recordCspViolation',
        (url: string, directive: string, blocked: string) => {
            violations.push(`${url} ${directive} ${blocked}`);
        },
    );
    // Install before application scripts, retaining earlier documents' reports across navigation.
    await page.addInitScript(() => {
        document.addEventListener('securitypolicyviolation', (event) => {
            globalThis
                .recordCspViolation(
                    location.pathname,
                    event.effectiveDirective,
                    event.blockedURI,
                )
                .catch(reportError);
        });
    });
    return violations;
}

async function openWithPolicy(page: Page, path: string, directive: string) {
    const response = await page.goto(path);
    expect(response?.ok()).toBe(true);
    expect(await response?.headerValue('content-security-policy')).toContain(
        directive,
    );
}

async function previewPaths(page: Page) {
    const sitemap = await page.request.get('sitemap.xml');
    expect(sitemap.ok()).toBe(true);
    return page.evaluate(
        (xml: string) => {
            const doc = new DOMParser().parseFromString(xml, 'application/xml');
            return Array.from(
                doc.getElementsByTagName('loc'),
                (loc) => new URL(loc.textContent ?? '').pathname,
            );
        },
        await sitemap.text(),
    );
}

for (const [profile, directive] of [
    ['same-origin', "default-src 'self'"],
    ['nonce', "'strict-dynamic'"],
] as const) {
    test.describe(profile, () => {
        test.use({ extraHTTPHeaders: { 'X-DPL-Test-Policy': profile } });

        test('every configured preview loads inside the shell and standalone', async ({
            page,
        }) => {
            test.setTimeout(120_000);
            const violations = await collectViolations(page);
            const paths = await previewPaths(page);
            expect(
                paths.some((path) =>
                    path.includes('/render-pattern/patterns/'),
                ),
            ).toBe(true);
            expect(
                paths.some((path) =>
                    path.includes('/render-pattern/patterns_jinja/'),
                ),
            ).toBe(true);
            for (const path of paths) {
                await test.step(path, async () => {
                    await openWithPolicy(
                        page,
                        path.replace('/render-pattern/', '/pattern/'),
                        directive,
                    );
                    await expect(
                        page.frameLocator('iframe').locator('body'),
                    ).toBeVisible();
                    await expect(page.locator('body')).toHaveCSS(
                        'display',
                        'grid',
                    );
                    await openWithPolicy(page, path, directive);
                    await expect(page.locator('body')).toBeVisible();
                    expect(violations).toEqual([]);
                });
            }
        });

        for (const sprites of ['patterns/atoms', 'patterns_jinja/components']) {
            test(`${sprites} sprites and shell controls work`, async ({
                page,
            }) => {
                const violations = await collectViolations(page);
                await openWithPolicy(
                    page,
                    `pattern/${sprites}/sprites/sprites.html`,
                    directive,
                );
                const icons = page
                    .frameLocator('iframe')
                    .getByRole('list', { name: 'Available icons' })
                    .first();
                await expect(icons.getByRole('listitem')).toHaveCount(4);
                await expect(icons.locator('use').first()).toHaveAttribute(
                    'href',
                    '#close',
                );
                await page
                    .getByRole('button', { name: 'M', exact: true })
                    .click();
                await expect(page.locator('iframe')).toHaveCSS(
                    'width',
                    '768px',
                );
                await page
                    .getByRole('tab', { name: 'Template config' })
                    .click();
                await expect(page.locator('code.yaml')).toBeVisible();
                const menu = page.getByRole('button', {
                    name: 'Pattern navigation',
                });
                await menu.click();
                await expect(menu).toHaveAttribute('aria-expanded', 'false');
                await menu.click();
                const search = page.getByRole('textbox', {
                    name: 'Search pattern library',
                });
                await search.fill('Pretty name for test molecule');
                await search.press('Enter');
                await expect(
                    page
                        .locator('#js-pattern-search-results-container a')
                        .first(),
                ).toBeVisible();
                expect(violations).toEqual([]);
            });
        }
    });
}

test('Django request nonces authorize project overrides and rotate on reload', async ({
    page,
}) => {
    await page.setExtraHTTPHeaders({ 'X-DPL-Test-Policy': 'nonce' });
    const violations = await collectViolations(page);
    const response = await page.goto('./');
    const nonce = await page
        .locator('script[src]')
        .first()
        .evaluate((el) => (el as HTMLScriptElement).nonce);
    expect(nonce).toBeTruthy();
    expect(await response?.headerValue('content-security-policy')).toContain(
        `'nonce-${nonce}'`,
    );
    await expect(page.locator('html')).toHaveAttribute(
        'data-project-script',
        'ready',
    );
    const style = await page
        .locator('html')
        .evaluate((el) =>
            getComputedStyle(el).getPropertyValue('--project-csp-style').trim(),
        );
    expect(style).toBe('ready');
    const brand = await page
        .locator('html')
        .evaluate((el) =>
            getComputedStyle(el).getPropertyValue('--project-csp-brand').trim(),
        );
    expect(brand).toBe('loaded');
    const next = await page.reload();
    const nextPolicy = await next?.headerValue('content-security-policy');
    expect(nextPolicy).toContain("'nonce-");
    expect(nextPolicy).not.toContain(nonce);
    expect(violations).toEqual([]);
});

// Deliberately exercise the reporter outside the shared no-console-errors fixture.
controlTest(
    'collector observes a blocked inline style inside the preview',
    async ({ page }) => {
        await page.setExtraHTTPHeaders({ 'X-DPL-Test-Policy': 'same-origin' });
        const violations = await collectViolations(page);
        // Deliver the violation as page content so browser automation privileges
        // cannot bypass the policy when inserting the style.
        await page.route('**/render-pattern/**', async (route) => {
            const response = await route.fetch();
            const body = (await response.text()).replace(
                '</head>',
                '<style>body { --blocked-control: unexpected; }</style></head>',
            );
            await route.fulfill({ response, body });
        });
        await page.goto('./');
        await expect
            .poll(() =>
                violations.some(
                    (message) =>
                        message.includes('/render-pattern/') &&
                        message.includes('style-src-elem'),
                ),
            )
            .toBe(true);
        const applied = await page
            .frameLocator('iframe')
            .locator('body')
            .evaluate((body) =>
                getComputedStyle(body).getPropertyValue('--blocked-control'),
            );
        expect(applied).toBe('');
    },
);
