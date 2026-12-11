export function toggleNav() {
    document.querySelector('.js-close-menu')?.addEventListener('click', () => {
        document.body.classList.toggle('nav-closed');
    });
}
