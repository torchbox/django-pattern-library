import { defineConfig } from '@playwright/test';

const port = Number(process.env.DPL_BROWSER_PORT ?? 8765);
if (!Number.isInteger(port) || port < 1 || port > 65535) {
    throw new Error('DPL_BROWSER_PORT must be an integer from 1 to 65535');
}
const baseURL = `http://127.0.0.1:${port}/django-pattern-library/demo/`;

export default defineConfig({
    testDir: './tests/browser',
    use: {
        baseURL,
        trace: 'retain-on-failure',
    },
    webServer: {
        command: `uv run --locked python -m django runserver 127.0.0.1:${port} --settings=tests.settings.production --noreload`,
        url: baseURL,
    },
});
