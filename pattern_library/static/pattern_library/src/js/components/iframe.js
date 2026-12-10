export function resizeIframe() {
    const body = document.querySelector('body');
    const patternIframe = document.querySelector('.js-iframe');
    const size = document.querySelector('.js-iframe-size');
    const resizeButtons = document.querySelectorAll('.js-resize-iframe');

    // Observe the element so the readout survives navigation within its frame.
    function updateSize() {
        size.textContent = `${patternIframe.clientWidth} x ${patternIframe.clientHeight}`;
        const width = patternIframe.style.width || '100%';
        for (const button of resizeButtons) {
            const active = width === presetWidth(button);
            button.classList.toggle('is-active', active);
            button.setAttribute('aria-pressed', String(active));
        }
    }

    function presetWidth(button) {
        const width = button.dataset.resize;
        return width === '100' ? '100%' : `${width}px`;
    }

    new ResizeObserver(updateSize).observe(patternIframe);

    // Remove the transition while dragging the resize handle.
    patternIframe.addEventListener('mousedown', function () {
        this.classList.remove('is-animatable');
    });

    patternIframe.addEventListener('mouseup', function () {
        this.classList.add('is-animatable');
    });

    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            body.classList.remove('iframe-open');
        }
    });

    resizeButtons.forEach((button) => {
        button.addEventListener('click', () => {
            patternIframe.style.width = presetWidth(button);
            updateSize();
        });
    });
}
