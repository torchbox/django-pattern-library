export function tabbedContent() {
    const list = document.querySelector('.tabbed-content__list');
    if (!list) {
        return;
    }

    const tabs = [
        ...list.querySelectorAll<HTMLAnchorElement>('a[href^="#"]'),
    ].flatMap((link) => {
        const panel = document.getElementById(link.hash.slice(1));
        const heading = link.closest('.tabbed-content__heading');
        if (!(panel && heading)) {
            return [];
        }
        return [{ link, panel, heading }];
    });

    const first = tabs[0];
    if (!first) {
        return;
    }
    list.setAttribute('role', 'tablist');

    function select(selected: HTMLAnchorElement) {
        for (const { link, panel, heading } of tabs) {
            const active = link === selected;
            link.setAttribute('aria-selected', String(active));
            link.tabIndex = active ? 0 : -1;
            panel.hidden = !active;
            panel.classList.toggle('tabbed-content__item--active', active);
            heading.classList.toggle('tabbed-content__heading--active', active);
        }
    }

    for (const [index, { link, panel, heading }] of tabs.entries()) {
        heading.setAttribute('role', 'presentation');
        link.id ||= `${panel.id}-tab`;
        link.setAttribute('role', 'tab');
        link.setAttribute('aria-controls', panel.id);
        panel.setAttribute('role', 'tabpanel');
        panel.setAttribute('aria-labelledby', link.id);
        panel.tabIndex = 0;

        link.addEventListener('click', (event) => {
            event.preventDefault();
            select(link);
        });
        link.addEventListener('focus', () => select(link));
        link.addEventListener('keydown', (event) => {
            const next = {
                ArrowLeft: (index + tabs.length - 1) % tabs.length,
                ArrowRight: (index + 1) % tabs.length,
                Home: 0,
                End: tabs.length - 1,
            }[event.key];
            if (next === undefined) {
                return;
            }
            event.preventDefault();
            tabs[next]?.link.focus();
        });
    }

    const active = tabs.find(({ heading }) =>
        heading.classList.contains('tabbed-content__heading--active'),
    );
    select((active ?? first).link);
}
