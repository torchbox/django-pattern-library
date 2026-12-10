import { expect, test } from '@playwright/test';

for (const template of [
    'patterns/atoms/sprites/sprites.html',
    'patterns_jinja/components/sprites/sprites.html',
]) {
    test(`shell and ${template} work under a same-origin CSP`, async ({
        page,
    }) => {
        await page.route('**/*', async (route) => {
            if (!route.request().isNavigationRequest()) return route.continue();
            const response = await route.fetch();
            await route.fulfill({
                response,
                headers: {
                    ...response.headers(),
                    'content-security-policy': "default-src 'self'",
                },
            });
        });
        await page.addInitScript(() => {
            window.cspViolations = [];
            document.addEventListener('securitypolicyviolation', (event) => {
                window.cspViolations.push([
                    event.effectiveDirective,
                    event.blockedURI,
                ]);
            });
        });

        await page.goto(`pattern/${template}`);
        const iframe = page.locator('iframe');
        const icons = iframe
            .contentFrame()
            .getByRole('list', { name: 'Available icons' })
            .first();
        await expect(icons.getByRole('listitem')).toHaveCount(4);
        await expect(icons.locator('use').first()).toHaveAttribute(
            'href',
            '#close',
        );
        await expect(page.locator('body')).toHaveCSS('display', 'grid');
        await page.getByRole('button', { name: 'M', exact: true }).click();
        await expect(iframe).toHaveCSS('width', '768px');
        for (const frame of page.frames()) {
            expect(await frame.evaluate(() => window.cspViolations)).toEqual(
                [],
            );
        }
    });
}
