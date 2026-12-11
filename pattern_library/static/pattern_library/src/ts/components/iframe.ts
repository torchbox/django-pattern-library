export function resizeIframe() {
    const patternIframe =
        document.querySelector<HTMLIFrameElement>('.js-iframe');
    const size = document.querySelector('.js-iframe-size');
    if (!patternIframe || !size) return;

    // Older project templates render the iframe without a resize container.
    const resizer =
        patternIframe.closest<HTMLElement>('.iframe-resizer') ?? patternIframe;
    const resizeButtons = document.querySelectorAll<HTMLButtonElement>(
        '.js-resize-iframe[data-resize]',
    );
    function presetWidth(button: HTMLButtonElement) {
        const width = button.dataset.resize ?? '';
        // Older project templates use unitless widths and 100 for Full.
        if (width === '100') return '100%';
        return /^\d+$/.test(width) ? `${width}px` : width;
    }

    // Observe the element so the readout survives navigation within its frame.
    const updateSize = () => {
        size.textContent = `${patternIframe.clientWidth} x ${patternIframe.clientHeight}`;
        const width = resizer.style.width || '100%';
        for (const button of resizeButtons) {
            const active = width === presetWidth(button);
            button.classList.toggle('is-active', active);
            button.setAttribute('aria-pressed', String(active));
        }
    };

    new ResizeObserver(updateSize).observe(patternIframe);

    // Remove the transition while dragging the resize handle.
    resizer.addEventListener('mousedown', () => {
        resizer.classList.remove('is-animatable');
    });
    resizer.addEventListener('mouseup', () => {
        resizer.classList.add('is-animatable');
    });

    document.addEventListener('keydown', (event) => {
        if (event.key === 'Escape') {
            document.body.classList.remove('iframe-open');
        }
    });

    for (const button of resizeButtons) {
        button.addEventListener('click', () => {
            resizer.style.width = presetWidth(button);
            updateSize();
        });
    }
}
