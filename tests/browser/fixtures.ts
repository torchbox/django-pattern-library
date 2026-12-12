import { test as base, expect } from '@playwright/test';

export { expect };

export const test = base.extend({
    page: async ({ page, baseURL }, use) => {
        if (!baseURL) {
            throw new Error('Expected a demo base URL');
        }
        const origin = new URL(baseURL).origin;
        const failures: string[] = [];
        page.on('pageerror', (error) => failures.push(error.message));
        page.on('console', (message) => {
            if (message.type() === 'error') {
                failures.push(message.text());
            }
        });
        page.on('request', (request) => {
            const url = new URL(request.url());
            if (url.protocol.startsWith('http') && url.origin !== origin) {
                failures.push(`External request: ${url.href}`);
            }
        });
        page.on('response', (response) => {
            if (response.status() >= 400) {
                failures.push(`${response.status()} ${response.url()}`);
            }
        });
        page.on('requestfailed', (request) => {
            const error = request.failure()?.errorText;
            // Navigating away can cancel downloads in the previous document.
            if (error && !/ABORTED|cancelled|canceled/iu.test(error)) {
                failures.push(`${error} ${request.url()}`);
            }
        });
        await use(page);
        expect(failures, 'Unexpected browser errors').toEqual([]);
    },
});
