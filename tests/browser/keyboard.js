// macOS WebKit uses Option+Tab to include links in keyboard navigation.
export function nextControl(browserName) {
    return browserName === 'webkit' && process.platform === 'darwin'
        ? 'Alt+Tab'
        : 'Tab';
}
