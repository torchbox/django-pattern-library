export default function () {
    const headings = document.querySelectorAll('.tabbed-content__heading');
    const panes = document.querySelectorAll('.tabbed-content__item');

    for (const link of document.querySelectorAll<HTMLAnchorElement>(
        '.tabbed-content__heading a[href^="#"]',
    )) {
        link.addEventListener('click', (event) => {
            const activePane = document.getElementById(link.hash.slice(1));
            if (!activePane) return;

            event.preventDefault();
            const heading = link.closest('.tabbed-content__heading');
            for (const item of headings) {
                item.classList.toggle(
                    'tabbed-content__heading--active',
                    item === heading,
                );
            }
            for (const pane of panes) {
                pane.classList.remove('tabbed-content__item--active');
            }
            activePane.classList.add('tabbed-content__item--active');
        });
    }
}
