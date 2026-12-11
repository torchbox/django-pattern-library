export default function () {
    const searchBox = document.querySelector<HTMLInputElement>(
        '#js-pattern-search-input',
    );
    const patternList = [
        ...document.querySelectorAll<HTMLAnchorElement>('a.list__item-link'),
    ];
    const patternListContainer = document.getElementById('sidebar-nav');
    const searchResultsContainer = document.getElementById(
        'js-pattern-search-results-container',
    );
    if (!searchBox || !patternListContainer || !searchResultsContainer) return;

    searchBox.addEventListener('keyup', (event) => {
        const query = searchBox.value.toLowerCase();
        if (!query) {
            searchResultsContainer.replaceChildren();
            patternListContainer.classList.remove('sidebar__nav--inactive');
            return;
        }
        if (event.key !== 'Enter') return;

        patternListContainer.classList.add('sidebar__nav--inactive');
        const matches = patternList.filter((item) =>
            item.textContent.toLowerCase().includes(query),
        );
        searchResultsContainer.replaceChildren();
        for (const item of matches) {
            const link = document.createElement('a');
            link.href = item.href;
            link.textContent =
                item.querySelector('.list__item-name')?.textContent ??
                item.textContent;
            const status = item.querySelector('.list__item-status');
            if (status) {
                const label = document.createElement('small');
                label.className = 'list__item-status';
                label.textContent = status.textContent;
                label.setAttribute('aria-hidden', 'true');
                link.ariaDescription = label.textContent;
                link.append(label);
            }
            searchResultsContainer.append(link);
        }
        if (!matches.length) {
            searchResultsContainer.textContent = 'No results found.';
        }
    });
}
