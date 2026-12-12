function storageKey(
    button: HTMLButtonElement,
    libraryRoot?: string,
): string | null {
    const path: string[] = [];
    let group = button.parentElement;
    if (!(libraryRoot && group?.matches('.js-list-item'))) {
        return null;
    }
    while (group) {
        const name = group.dataset['patternGroup'];
        if (!name) {
            return null;
        }
        path.unshift(name);
        group = group.parentElement?.closest('.js-list-item') ?? null;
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

export function persistMenu() {
    const nav = document.getElementById('sidebar-nav');
    if (!nav) {
        return;
    }
    // Older sidebar templates identify the active pattern only by its link.
    if (!nav.querySelector('[aria-current="page"]')) {
        const current = [
            ...nav.querySelectorAll<HTMLAnchorElement>(
                'a.list__item-link[href]',
            ),
        ].find(
            (link) =>
                link.origin === location.origin &&
                link.pathname === location.pathname,
        );
        if (current) {
            current.setAttribute('aria-current', 'page');
            current.classList.add('is-active');
        }
    }

    const controls = new Map<HTMLButtonElement, string | null>();
    for (const button of nav.querySelectorAll<HTMLButtonElement>(
        '.js-toggle-pattern',
    )) {
        const key = storageKey(button, nav.dataset['libraryRoot']);
        controls.set(button, key);
        button.addEventListener('click', () => {
            const open = button.getAttribute('aria-expanded') !== 'true';
            setExpanded(button, open);
            if (key === null) {
                return;
            }
            try {
                if (open) {
                    globalThis.localStorage.setItem(key, 'open');
                } else {
                    globalThis.localStorage.removeItem(key);
                }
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
            if (!open && key !== null) {
                try {
                    open = globalThis.localStorage.getItem(key) === 'open';
                } catch {
                    // Showing the current pattern requires no stored state.
                }
            }
            setExpanded(button, open);
        }
    }

    restore();
    globalThis.addEventListener('pageshow', (event) => {
        if (event.persisted) {
            restore();
        }
    });
}
