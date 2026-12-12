import { platform } from 'node:process';
import type { PlaywrightWorkerOptions } from '@playwright/test';

// macOS WebKit uses Option+Tab to include links in keyboard navigation.
export function nextControl(
    browserName: PlaywrightWorkerOptions['browserName'],
) {
    return browserName === 'webkit' && platform === 'darwin'
        ? 'Alt+Tab'
        : 'Tab';
}
