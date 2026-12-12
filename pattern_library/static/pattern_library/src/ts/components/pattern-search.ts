export function patternSearch() {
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
    const status = document.getElementById('pattern-search-status');
    if (!(searchBox && patternListContainer && searchResultsContainer)) {
        return;
    }

    searchBox.addEventListener('input', () => {
        if (searchBox.value) {
            return;
        }
        searchResultsContainer.replaceChildren();
        if (status) {
            status.textContent = '';
        }
        patternListContainer.classList.remove('sidebar__nav--inactive');
    });

    searchBox.addEventListener('keyup', (event) => {
        const query = searchBox.value.toLowerCase();
        if (event.key !== 'Enter' || !query) {
            return;
        }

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
            const itemStatus = item.querySelector('.list__item-status');
            if (itemStatus) {
                const label = document.createElement('small');
                label.className = 'list__item-status';
                label.textContent = itemStatus.textContent;
                label.setAttribute('aria-hidden', 'true');
                link.ariaDescription = label.textContent;
                link.append(label);
            }
            searchResultsContainer.append(link);
        }
        if (status) {
            const count = matches.length;
            status.textContent = count
                ? `${count} ${count === 1 ? 'result' : 'results'} found.`
                : 'No results found.';
        } else if (!matches.length) {
            searchResultsContainer.textContent = 'No results found.';
        }
    });
}
