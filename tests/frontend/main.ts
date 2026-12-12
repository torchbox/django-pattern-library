document.addEventListener('DOMContentLoaded', () => {
    for (const accordion of document.querySelectorAll('[data-accordion]')) {
        const panels = accordion.querySelectorAll('[data-accordion-panel]');
        for (const [index, panel] of panels.entries()) {
            const toggle = panel.querySelector('[data-accordion-toggle]');
            const content = panel.querySelector<HTMLElement>(
                '[data-accordion-content]',
            );
            if (!(toggle && content)) {
                continue;
            }

            const setOpen = (open: boolean) => {
                toggle.setAttribute('aria-pressed', String(open));
                toggle.setAttribute('aria-expanded', String(open));
                content.hidden = !open;
            };

            setOpen(index === 0);
            toggle.addEventListener('click', () => {
                setOpen(toggle.getAttribute('aria-expanded') !== 'true');
            });
        }
    }
});
