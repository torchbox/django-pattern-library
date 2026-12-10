export default function () {
    const id = location.pathname.split('/pattern/')[1];
    const currentPattern = id && document.getElementById(id);
    if (!currentPattern) return;

    currentPattern.classList.add('is-active');
    let group = currentPattern.closest('.js-list-item');
    while (group) {
        for (const item of group.querySelectorAll(
            ':scope > .js-toggle-pattern, :scope > ul',
        )) {
            item.classList.add('is-open');
        }
        group = group.parentElement?.closest('.js-list-item') ?? null;
    }
}
