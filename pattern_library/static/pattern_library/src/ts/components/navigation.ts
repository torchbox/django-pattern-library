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
    document.querySelector('.js-close-menu')?.addEventListener('click', () => {
        document.body.classList.toggle('nav-closed');
    });
}
