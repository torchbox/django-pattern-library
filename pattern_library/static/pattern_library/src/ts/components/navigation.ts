export function toggleNavItems() {
    for (const button of document.querySelectorAll('.js-toggle-pattern')) {
        button.addEventListener('click', () => {
            const open = button.classList.toggle('is-open');
            button
                .closest('.js-list-item')
                ?.querySelectorAll(':scope > ul')
                .forEach((list) => {
                    list.classList.toggle('is-open', open);
                });
        });
    }
}

export function toggleNav() {
    const button = document.querySelector<HTMLElement>('.js-close-menu');
    const sidebar = document.querySelector<HTMLElement>('.sidebar');
    if (!button || !sidebar) return;

    const setOpen = (open: boolean) => {
        document.body.classList.toggle('nav-closed', !open);
        if (!open && sidebar.contains(document.activeElement)) button.focus();
        sidebar.inert = !open;
        button.setAttribute('aria-expanded', String(open));
    };

    setOpen(!window.matchMedia('(max-width: 600px)').matches);
    button.addEventListener('click', (event) => {
        event.preventDefault();
        setOpen(sidebar.inert);
    });
}
