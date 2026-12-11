function storageKey(button: HTMLButtonElement, libraryRoot: string): string {
    const path = [];
    let group = button.closest<HTMLElement>('[data-pattern-group]');
    while (group) {
        path.unshift(group.dataset.patternGroup);
        group = group.parentElement?.closest('[data-pattern-group]') ?? null;
    }
    return `django-pattern-library:menu:${JSON.stringify([libraryRoot, ...path])}`;
}

function setExpanded(button: HTMLButtonElement, open: boolean) {
    button.setAttribute('aria-expanded', String(open));
    button.classList.toggle('is-open', open);
    for (const list of button.parentElement?.querySelectorAll(':scope > ul') ??
        []) {
        list.classList.toggle('is-open', open);
    }
}

export default function () {
    const nav = document.getElementById('sidebar-nav');
    if (!nav) return;
    const controls = new Map<HTMLButtonElement, string>();
    for (const button of nav.querySelectorAll<HTMLButtonElement>(
        '.js-toggle-pattern',
    )) {
        const key = storageKey(button, nav.dataset.libraryRoot ?? '');
        controls.set(button, key);
        button.addEventListener('click', () => {
            const open = button.getAttribute('aria-expanded') !== 'true';
            setExpanded(button, open);
            try {
                if (open) window.localStorage.setItem(key, 'open');
                else window.localStorage.removeItem(key);
            } catch {
                // The disclosure remains usable when storage is unavailable.
            }
        });
    }

    function restore() {
        for (const [button, key] of controls) {
            let open = Boolean(
                button.parentElement?.querySelector('[aria-current="page"]'),
            );
            if (!open) {
                try {
                    open = window.localStorage.getItem(key) === 'open';
                } catch {
                    // Showing the current pattern requires no stored state.
                }
            }
            setExpanded(button, open);
        }
    }

    restore();
    window.addEventListener('pageshow', (event) => {
        if (event.persisted) restore();
    });
}
