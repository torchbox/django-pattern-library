import { env } from 'node:process';
import { defineConfig } from '@playwright/test';

const staticRoot = env['DPL_STATIC_ROOT'];
const port = Number(env['DPL_BROWSER_PORT'] ?? 8765);
if (!Number.isInteger(port) || port < 1 || port > 65_535) {
    throw new Error('DPL_BROWSER_PORT must be an integer from 1 to 65535');
}
const baseUrl = `http://127.0.0.1:${port}/django-pattern-library/demo/`;

export default defineConfig({
    snapshotPathTemplate: '{testDir}/snapshots/{arg}{ext}',
    testIgnore: staticRoot ? [] : '**/static.spec.ts',
    reporter: env['CI'] ? [['list'], ['html', { open: 'never' }]] : 'list',
    testDir: './tests/browser',
    use: {
        baseURL: baseUrl,
        screenshot: 'only-on-failure',
        trace: 'retain-on-failure',
    },
    webServer: {
        ...(staticRoot ? { cwd: staticRoot } : {}),
        command: staticRoot
            ? `python3 -m http.server ${port} --bind 127.0.0.1`
            : `uv run --locked python -m django runserver 127.0.0.1:${port} --settings=tests.settings.browser --noreload`,
        url: baseUrl,
    },
});
